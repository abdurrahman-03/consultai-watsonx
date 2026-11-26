"""Advisory report contracts, distinct from an agent's draft and runtime proof."""

from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from app.schemas.architect_synthesis import Approach, ArchitectSynthesisV2, ResolvedReference
from app.schemas.readiness import ReadinessEvidence, ReadinessInput, ReadinessResult
from app.schemas.request import AssessmentRequest

Text = Annotated[str, StringConstraints(min_length=1, max_length=2000, pattern=r"\S")]
ReportApproach = Literal[Approach, "no_change"]
Feasibility = Literal["conditionally_feasible", "not_feasible", "insufficient_information"]
Severity = Literal["low", "medium", "high", "unknown"]
AssessmentId = Annotated[str, StringConstraints(
    pattern=r"^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$",
)]


class ReportModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", revalidate_instances="always")


class CandidateKpi(ReportModel):
    name: Text
    definition: Text
    # Candidate metrics only; baseline collection and targets require a later contract.
    target: None
    alert_threshold: None


class AiValueAssessment(ReportModel):
    decision: Literal[
        "ai_advantage_identified", "prefer_simpler_automation",
        "no_change_recommended", "insufficient_information",
    ]
    rationale: Text


class BusinessAnalysis(ReportModel):
    problem_summary: Text
    objectives: list[Text] = Field(min_length=1, max_length=12)
    stakeholders: list[Text] = Field(max_length=12)
    requirements: list[Text] = Field(max_length=16)
    expected_benefits: list[Text] = Field(max_length=12)
    business_kpis: list[CandidateKpi] = Field(max_length=8)
    ai_value_assessment: AiValueAssessment


class TechnicalSummary(ReportModel):
    recommended_approach: ReportApproach
    feasibility: Feasibility
    rationale: Text
    conditions: list[Text] = Field(min_length=1, max_length=12)
    alternative_approaches: list[ReportApproach] = Field(max_length=8)
    data_requirements: list[Text] = Field(max_length=12)
    recommended_technologies: list[Text] = Field(max_length=12)
    architecture_components: list[Text] = Field(max_length=12)
    technical_kpis: list[CandidateKpi] = Field(max_length=8)
    implementation_complexity: Literal["low", "medium", "high", "unknown"]
    architect_disagreements: list[Text] = Field(max_length=8)


class TechnicalAssessment(TechnicalSummary):
    architect_synthesis: ArchitectSynthesisV2 | None

    @model_validator(mode="after")
    def explain_architect_changes(self) -> Self:
        source = self.architect_synthesis
        if source is None:
            if self.architect_disagreements:
                raise ValueError("Cannot cite disagreements without architect synthesis")
        elif (
            (self.recommended_approach, self.feasibility)
            != (source.recommendation.approach, source.recommendation.feasibility)
            and not self.architect_disagreements
        ):
            raise ValueError("Changed architect conclusions require an explanation")
        if (self.recommended_approach == "insufficient_information"
                and self.feasibility != "insufficient_information"):
            raise ValueError("An unknown approach requires insufficient-information feasibility")
        return self


class RiskItem(ReportModel):
    risk: Text
    severity: Severity
    mitigation: Text
    proposed_owner: Text | None


class RiskAssessment(ReportModel):
    overall_risk: Literal["unknown", "provisional_low", "provisional_medium", "provisional_high"]
    rationale: Text
    evidence: list[ReadinessEvidence] = Field(max_length=8)
    risks: list[RiskItem] = Field(max_length=16)
    human_oversight: list[Text] = Field(max_length=12)
    governance_recommendations: list[Text] = Field(max_length=12)
    formal_compliance_assessment: Literal["not_performed"]

    @model_validator(mode="after")
    def require_support_for_risk_rating(self) -> Self:
        if self.overall_risk != "unknown" and not any(
            item.source_kind != "model_output" for item in self.evidence
        ):
            raise ValueError("A provisional risk rating requires non-model evidence")
        return self


class RoadmapPhase(ReportModel):
    phase: Text
    objective: Text
    tasks: list[Text] = Field(min_length=1, max_length=12)
    deliverables: list[Text] = Field(min_length=1, max_length=12)
    estimated_duration: None


class ReportFindings(ReportModel):
    executive_summary: str = Field(min_length=1, max_length=4000, pattern=r"\S")
    business_analysis: BusinessAnalysis
    technical_assessment: TechnicalAssessment
    risk_assessment: RiskAssessment
    implementation_roadmap: list[RoadmapPhase] = Field(max_length=8)
    recommendations: list[Text] = Field(min_length=1, max_length=12)


class ReportSections(ReportFindings):
    """Historical flat metadata bounds for draft/report v1."""

    assumptions: list[Text] = Field(max_length=16)
    missing_information: list[Text] = Field(max_length=16)
    limitations: list[Text] = Field(min_length=1, max_length=12)


class AssessmentDraft(ReportSections):
    """Agent-proposed findings; never accept IDs, traces or aggregate scores here."""

    schema_version: Literal["consulting_draft.v1"]
    readiness_input: ReadinessInput


class ReportEnvelope(ReportModel):
    """Backend-built advisory report; its shape alone cannot authenticate execution."""

    assessment_id: AssessmentId
    request: AssessmentRequest
    ai_readiness: ReadinessResult
    architect_references: list[ResolvedReference] = Field(max_length=3)
    report_status: Literal["draft_requires_human_review"]
    evidence_status: Literal["advisory_unverified"]
    execution_verification: Literal["not_established_by_contract_validation"]


class AssessmentReport(ReportSections, ReportEnvelope):
    schema_version: Literal["assessment_report.v1"]


class SourceMetadata(ReportModel):
    assumptions: list[Text] = Field(max_length=12)
    missing_information: list[Text] = Field(max_length=12)
    limitations: list[Text] = Field(max_length=12)


class ContributionMetadata(SourceMetadata):
    limitations: list[Text] = Field(min_length=1, max_length=12)


class ReportMetadataBySource(ReportModel):
    """Exact per-source lists; no paraphrasing, deduplication or truncation."""

    lead: SourceMetadata
    business_analyst: ContributionMetadata
    solution_architect: ContributionMetadata
    risk_analyst: ContributionMetadata


class AssessmentReportV2(ReportFindings, ReportEnvelope):
    schema_version: Literal["assessment_report.v2"]
    metadata_by_source: ReportMetadataBySource
