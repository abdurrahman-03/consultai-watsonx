"""Proposed native-specialist responses; contracts do not prove participation."""

from typing import Literal, Self

from pydantic import Field, field_validator, model_validator

from app.schemas.assessment import (
    BusinessAnalysis, ReportModel, RiskAssessment, RoadmapPhase, TechnicalSummary, Text,
)
from app.schemas.readiness import DimensionAssessment


class BusinessAnalystContribution(ReportModel):
    schema_version: Literal["business_analysis.v1"]
    business_analysis: BusinessAnalysis
    business_value: DimensionAssessment
    organizational_readiness: DimensionAssessment
    assumptions: list[Text] = Field(max_length=12)
    missing_information: list[Text] = Field(max_length=12)
    limitations: list[Text] = Field(min_length=1, max_length=12)

    @model_validator(mode="after")
    def unknown_value_cannot_be_scored(self) -> Self:
        if (self.business_analysis.ai_value_assessment.decision == "insufficient_information"
                and self.business_value.score is not None):
            raise ValueError("Insufficient business information requires an unscored dimension")
        return self


class RiskAnalystContribution(ReportModel):
    schema_version: Literal["risk_analysis.v1"]
    risk_assessment: RiskAssessment
    risk_manageability: DimensionAssessment
    assumptions: list[Text] = Field(max_length=12)
    missing_information: list[Text] = Field(max_length=12)
    limitations: list[Text] = Field(min_length=1, max_length=12)


class ContributionReferences(ReportModel):
    """Fixed role/version selectors into separately supplied, trusted run records.

    These selectors are not runtime IDs or evidence that an agent executed.
    """

    business: Literal["business_analyst:business_analysis.v1"]
    architect: Literal["Untitled_Agent_1_8781x2:architect_synthesis.v2"]
    risk: Literal["risk_analyst:risk_analysis.v1"]


class LeadReadinessInputs(ReportModel):
    data_readiness: DimensionAssessment
    technical_feasibility: DimensionAssessment


class AssessmentDraftV2(ReportModel):
    """Lead-authored synthesis and source selectors, with no copied child objects."""

    schema_version: Literal["consulting_draft.v2"]
    contribution_references: ContributionReferences
    executive_summary: str = Field(min_length=1, max_length=4000, pattern=r"\S")
    technical_assessment: TechnicalSummary
    readiness_inputs: LeadReadinessInputs
    implementation_roadmap: list[RoadmapPhase] = Field(max_length=8)
    recommendations: list[Text] = Field(min_length=1, max_length=12)
    # Lead-only metadata; Python retains these and the exact child lists in
    # separate bounded report-v2 groups, without truncation or deduplication.
    assumptions: list[Text] = Field(max_length=12)
    missing_information: list[Text] = Field(max_length=12)
    limitations: list[Text] = Field(max_length=12)


class CollaborationFailure(ReportModel):
    schema_version: Literal["consulting_failure.v1"]
    status: Literal["error"]
    stage: Literal["business_analyst", "solution_architect", "risk_analyst", "synthesis"]
    code: Literal[
        "invalid_assessment_request", "missing_specialist_result",
        "invalid_specialist_result", "architect_tool_failure",
    ]
    retryable: Literal[False]

    @field_validator("retryable", mode="before")
    @classmethod
    def explicit_false(cls, value):
        if value is not False:
            raise ValueError("Retryable must be the boolean false")
        return value
