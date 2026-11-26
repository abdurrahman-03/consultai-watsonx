"""Match separately retained child results to a draft; never infer execution."""

from typing import Literal

from pydantic import ValidationError

from app.schemas.assessment import (
    AssessmentDraft, AssessmentReport, AssessmentReportV2, ReportFindings, ReportMetadataBySource,
)
from app.schemas.architect_synthesis import SynthesisEvidence
from app.schemas.collaboration import (
    AssessmentDraftV2, BusinessAnalystContribution, CollaborationFailure, RiskAnalystContribution,
)
from app.schemas.readiness import ReadinessInput
from app.schemas.request import AssessmentRequest
from app.services.contract_json import ContractJsonRejected, parse_contract_json
from app.services.report_service import (
    AssessmentRejected, assemble_reference_report, build_assessment_report,
)
from app.services.synthesis_validation import Policy, SynthesisRejected, validate_synthesis

SpecialistRole = Literal["business_analyst", "risk_analyst"]


class CollaborationRejected(ValueError):
    """Static rejection, without model text or trace contents."""


def _parse_model(content: str, model):
    try:
        return model.model_validate(parse_contract_json(content))
    except ContractJsonRejected as exc:
        raise CollaborationRejected(str(exc)) from None
    except ValidationError:
        raise CollaborationRejected("invalid_collaboration_schema") from None


def validate_specialist_response(
    content: str, *, role: SpecialistRole,
) -> BusinessAnalystContribution | RiskAnalystContribution:
    if role == "business_analyst":
        return _parse_model(content, BusinessAnalystContribution)
    if role == "risk_analyst":
        return _parse_model(content, RiskAnalystContribution)
    raise CollaborationRejected("unknown_specialist_role")


def build_collaborative_report(
    request: AssessmentRequest,
    draft_json: str,
    *,
    business_json: str | None,
    architect_json: str | None,
    risk_json: str | None,
    architect_evidence: SynthesisEvidence,
    policy: Policy,
) -> AssessmentReport | AssessmentReportV2:
    """Require separate collected results; do not reconstruct them from the draft.

    Exact section matching is a local evidence check, not proof of the claimed
    authors, an authenticated runtime trace or a live environment. No calls/retries.
    """
    raw_draft = parse_contract_json_safe(draft_json)
    if raw_draft.get("schema_version") == "consulting_failure.v1":
        _parse_model(draft_json, CollaborationFailure)
        raise CollaborationRejected("collaboration_reported_failure")
    if any(item is None for item in (business_json, architect_json, risk_json)):
        raise CollaborationRejected("missing_specialist_record")
    if not isinstance(architect_evidence, SynthesisEvidence):
        raise CollaborationRejected("missing_architect_evidence")
    if raw_draft.get("schema_version") == "consulting_draft.v2":
        return _build_reference_report(
            request, raw_draft, business_json=business_json, architect_json=architect_json,
            risk_json=risk_json, architect_evidence=architect_evidence, policy=policy,
        )
    draft = _parse_model(draft_json, AssessmentDraft)
    business = validate_specialist_response(business_json, role="business_analyst")
    risk = validate_specialist_response(risk_json, role="risk_analyst")
    try:
        architect = validate_synthesis(architect_json, architect_evidence, policy=policy)
    except SynthesisRejected as exc:
        raise CollaborationRejected(str(exc)) from None
    if architect.schema_version != "architect_synthesis.v2":
        raise CollaborationRejected("unsupported_collaboration_architect_version")
    if draft.business_analysis != business.business_analysis:
        raise CollaborationRejected("business_contribution_mismatch")
    if draft.risk_assessment != risk.risk_assessment:
        raise CollaborationRejected("risk_contribution_mismatch")
    dimensions = draft.readiness_input.dimensions
    if (dimensions.business_value != business.business_value
            or dimensions.organizational_readiness != business.organizational_readiness
            or dimensions.risk_manageability != risk.risk_manageability):
        raise CollaborationRejected("specialist_readiness_mismatch")
    if draft.technical_assessment.architect_synthesis != architect:
        raise CollaborationRejected("architect_contribution_mismatch")
    try:
        return build_assessment_report(request, draft_json, policy=policy, architect_evidence=architect_evidence)
    except AssessmentRejected as exc:
        raise CollaborationRejected(str(exc)) from None


def _build_reference_report(
    request: AssessmentRequest, document: dict, *, business_json: str,
    architect_json: str, risk_json: str, architect_evidence: SynthesisEvidence, policy: Policy,
) -> AssessmentReportV2:
    if policy not in ("general", "invoice_reminders"):
        raise CollaborationRejected("unknown_validation_policy")
    # Preflight actual child outputs BEFORE constructing any report or resolving
    # lead references. A failed child is never replaced with a lead-authored copy.
    try:
        business = validate_specialist_response(business_json, role="business_analyst")
    except CollaborationRejected:
        raise CollaborationRejected("invalid_business_contribution") from None
    try:
        risk = validate_specialist_response(risk_json, role="risk_analyst")
    except CollaborationRejected:
        raise CollaborationRejected("invalid_risk_contribution") from None
    try:
        architect = validate_synthesis(architect_json, architect_evidence, policy=policy)
    except SynthesisRejected as exc:
        raise CollaborationRejected(str(exc)) from None
    if architect.schema_version != "architect_synthesis.v2":
        raise CollaborationRejected("unsupported_collaboration_architect_version")
    try:
        draft = AssessmentDraftV2.model_validate(document)
    except ValidationError:
        raise CollaborationRejected("invalid_collaboration_schema") from None

    # Each constant selector was checked by the v2 model and resolves to exactly
    # one required role/version in this bundle. Do not create a synthetic v1
    # model response as an intermediate artifact.
    metadata_fields = {"assumptions", "missing_information", "limitations"}
    sections = draft.model_dump(exclude={
        "schema_version", "contribution_references", "readiness_inputs", *metadata_fields,
    })
    sections["business_analysis"] = business.business_analysis.model_dump()
    sections["risk_assessment"] = risk.risk_assessment.model_dump()
    sections["technical_assessment"]["architect_synthesis"] = architect.model_dump()
    # Keep each source's exact lists and original per-contribution bounds. V1's
    # historical flat limits are not extended or silently bypassed.
    try:
        metadata = ReportMetadataBySource.model_validate({
            role: source.model_dump(include=metadata_fields)
            for role, source in (
                ("lead", draft), ("business_analyst", business),
                ("solution_architect", architect), ("risk_analyst", risk),
            )
        })
        ReportFindings.model_validate(sections)
    except ValidationError:
        raise CollaborationRejected("assembled_report_invalid_or_too_large") from None
    inputs = ReadinessInput.model_validate({
        "schema_version": "readiness_input.v1",
        "dimensions": {
            "business_value": business.business_value,
            "organizational_readiness": business.organizational_readiness,
            "risk_manageability": risk.risk_manageability,
            "data_readiness": draft.readiness_inputs.data_readiness,
            "technical_feasibility": draft.readiness_inputs.technical_feasibility,
        },
    })
    try:
        return assemble_reference_report(
            request, sections, inputs, metadata, policy=policy, architect_evidence=architect_evidence,
        )
    except AssessmentRejected as exc:
        raise CollaborationRejected(str(exc)) from None


def parse_contract_json_safe(content: str) -> dict:
    try:
        return parse_contract_json(content)
    except ContractJsonRejected as exc:
        raise CollaborationRejected(str(exc)) from None
