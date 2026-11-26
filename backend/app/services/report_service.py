"""Offline acceptance boundary for draft findings and backend-computed reports."""

from uuid import uuid4

from pydantic import ValidationError

from app.schemas.assessment import (
    AssessmentDraft, AssessmentReport, AssessmentReportV2, ReportFindings,
    ReportMetadataBySource, ReportSections,
)
from app.schemas.architect_synthesis import SynthesisEvidence
from app.schemas.readiness import ReadinessInput
from app.schemas.request import AssessmentRequest
from app.services.contract_json import ContractJsonRejected, parse_contract_json
from app.services.readiness_scoring import calculate_readiness_score
from app.services.synthesis_validation import (
    Policy, SynthesisRejected, resolve_source_references, validate_synthesis,
)


class AssessmentRejected(ValueError):
    """Static error code only, without client/model content or raw diagnostics."""


def _parse(content: str) -> dict:
    try:
        return parse_contract_json(content)
    except ContractJsonRejected as exc:
        raise AssessmentRejected(str(exc)) from None


def parse_assessment_request(content: str) -> AssessmentRequest:
    document = _parse(content)
    try:
        return AssessmentRequest.model_validate(document)
    except ValidationError:
        raise AssessmentRejected("invalid_assessment_request") from None


def build_assessment_report(
    request: AssessmentRequest,
    draft_json: str,
    *,
    policy: Policy,
    architect_evidence: SynthesisEvidence | None = None,
) -> AssessmentReport:
    """Recompute readiness and attach application-owned metadata without cloud I/O.

    Select policy and evidence in trusted application code, never from the draft.
    Retain the raw draft separately when adding the eventual API invocation.
    """
    if policy not in ("general", "invoice_reminders"):
        raise AssessmentRejected("unknown_validation_policy")
    try:
        original_request = AssessmentRequest.model_validate(request)
    except ValidationError:
        raise AssessmentRejected("invalid_assessment_request") from None
    document = _parse(draft_json)
    try:
        draft = AssessmentDraft.model_validate(document)
    except ValidationError:
        raise AssessmentRejected("invalid_assessment_draft") from None

    return assemble_assessment_report(
        original_request,
        draft.model_dump(exclude={"schema_version", "readiness_input"}),
        draft.readiness_input,
        policy=policy,
        architect_evidence=architect_evidence,
    )


def assemble_assessment_report(
    request: AssessmentRequest,
    sections: dict,
    readiness_input: ReadinessInput,
    *,
    policy: Policy,
    architect_evidence: SynthesisEvidence | None = None,
) -> AssessmentReport:
    """Build a historical v1 report with its original flat metadata bounds."""
    return _assemble_report(
        request, sections, readiness_input, policy=policy, architect_evidence=architect_evidence,
        report_model=AssessmentReport, findings_model=ReportSections,
    )


def assemble_reference_report(
    request: AssessmentRequest,
    sections: dict,
    readiness_input: ReadinessInput,
    metadata_by_source: ReportMetadataBySource,
    *,
    policy: Policy,
    architect_evidence: SynthesisEvidence,
) -> AssessmentReportV2:
    """Build v2 with separately validated, bounded source metadata."""
    return _assemble_report(
        request, sections, readiness_input, policy=policy, architect_evidence=architect_evidence,
        report_model=AssessmentReportV2, findings_model=ReportFindings,
        metadata_by_source=metadata_by_source,
    )


def _assemble_report(
    request: AssessmentRequest,
    sections: dict,
    readiness_input: ReadinessInput,
    *,
    policy: Policy,
    architect_evidence: SynthesisEvidence | None,
    report_model: type[AssessmentReport] | type[AssessmentReportV2],
    findings_model: type[ReportSections] | type[ReportFindings],
    metadata_by_source: ReportMetadataBySource | None = None,
) -> AssessmentReport | AssessmentReportV2:
    """Apply common request, scoring and evidence checks to both report versions.

    This is application composition, not repair of a rejected raw draft.
    """
    if policy not in ("general", "invoice_reminders"):
        raise AssessmentRejected("unknown_validation_policy")
    try:
        original_request = AssessmentRequest.model_validate(request)
    except ValidationError:
        raise AssessmentRejected("invalid_assessment_request") from None
    try:
        findings = findings_model.model_validate(sections)
        inputs = ReadinessInput.model_validate(readiness_input)
        if report_model is AssessmentReportV2:
            metadata_by_source = ReportMetadataBySource.model_validate(metadata_by_source)
    except ValidationError:
        raise AssessmentRejected("invalid_report_assembly") from None
    readiness = calculate_readiness_score(inputs.model_dump())
    if (findings.technical_assessment.feasibility == "insufficient_information"
            and inputs.dimensions.technical_feasibility.score is not None):
        raise AssessmentRejected("insufficient_information_has_technical_score")
    if (findings.business_analysis.ai_value_assessment.decision == "insufficient_information"
            and inputs.dimensions.business_value.score is not None):
        raise AssessmentRejected("insufficient_information_has_business_score")

    synthesis = findings.technical_assessment.architect_synthesis
    references = []
    if synthesis is None:
        if policy == "invoice_reminders":
            raise AssessmentRejected("invoice_policy_requires_architect_synthesis")
        if architect_evidence is not None:
            raise AssessmentRejected("unused_architect_evidence")
    else:
        if architect_evidence is None:
            raise AssessmentRejected("missing_architect_evidence")
        try:
            validate_synthesis(synthesis.model_dump_json(), architect_evidence, policy=policy)
            references = resolve_source_references(synthesis, architect_evidence)
        except SynthesisRejected as exc:
            raise AssessmentRejected(str(exc)) from None
        # Preserve the direct intake-to-tool mapping; never reconstruct actual arguments
        # from generated narration. Other optional business context stays in request.
        expected = {
            "industry": original_request.industry,
            "business_problem": original_request.business_problem,
            "objectives": original_request.desired_outcome,
            "available_data": original_request.available_data or "",
            "constraints": original_request.constraints or "",
        }
        if synthesis.supplied_facts.model_dump(exclude={"verification"}) != expected:
            raise AssessmentRejected("architect_request_mismatch")

    metadata = {} if metadata_by_source is None else {"metadata_by_source": metadata_by_source}
    return report_model(
        **findings.model_dump(),
        **metadata,
        schema_version="assessment_report.v2" if report_model is AssessmentReportV2 else "assessment_report.v1",
        assessment_id=str(uuid4()),
        request=original_request,
        ai_readiness=readiness,
        architect_references=references,
        report_status="draft_requires_human_review",
        evidence_status="advisory_unverified",
        execution_verification="not_established_by_contract_validation",
    )
