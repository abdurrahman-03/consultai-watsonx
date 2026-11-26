"""Evidence-aware inputs and locally computed outputs for the heuristic rubric."""

from copy import deepcopy
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator

Text = Annotated[str, StringConstraints(min_length=1, max_length=2000, pattern=r"\S")]
Score = Annotated[int, Field(
    strict=True, ge=0, le=100, json_schema_extra={"enum": [0, 25, 50, 75, 100]},
)]


class ReadinessModel(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", revalidate_instances="always")


class ReadinessEvidence(ReadinessModel):
    """Caller assertions, not retrieved or authenticated source records."""

    source_kind: Literal["user_statement", "document", "system_record", "model_output"]
    reference: Text
    observation: Text


def dimension_schema(schema: dict) -> None:
    """Publish the existing cross-field rules as two closed JSON alternatives.

    Python validation remains authoritative, including strict integer handling.
    Evidence source labels are assertions, not authenticated source records.
    """
    unscored = deepcopy(schema)
    scored = deepcopy(schema)
    unscored["properties"]["score"] = {"type": "null"}
    unscored["properties"]["missing_information"]["minItems"] = 1
    scored["properties"]["score"] = next(
        item for item in scored["properties"]["score"]["anyOf"] if item.get("type") == "integer"
    )
    scored["properties"]["missing_information"]["maxItems"] = 0
    scored["properties"]["evidence"].update({
        "minItems": 1,
        "contains": {
            "type": "object",
            "properties": {"source_kind": {"enum": ["user_statement", "document", "system_record"]}},
            "required": ["source_kind"],
        },
    })
    title = schema.get("title", "DimensionAssessment")
    schema.clear()
    schema.update(title=title, anyOf=[unscored, scored])


class DimensionAssessment(ReadinessModel):
    model_config = ConfigDict(json_schema_extra=dimension_schema)

    score: Score | None
    justification: Text
    evidence: list[ReadinessEvidence] = Field(max_length=8)
    missing_information: list[Text] = Field(max_length=8)

    @field_validator("score")
    @classmethod
    def anchored_score(cls, value: int | None) -> int | None:
        if value is not None and value not in (0, 25, 50, 75, 100):
            raise ValueError("Score must use a rubric anchor")
        return value

    @model_validator(mode="after")
    def evidence_required_for_rating(self) -> Self:
        if self.score is None:
            if not self.missing_information:
                raise ValueError("An unscored dimension requires an explicit information gap")
        else:
            if not any(item.source_kind != "model_output" for item in self.evidence):
                raise ValueError("A score requires evidence beyond model output")
            if self.missing_information:
                raise ValueError("Resolve material information gaps before assigning a score")
        return self


class ReadinessDimensions(ReadinessModel):
    # Fixed fields prevent omitted, duplicated or substituted dimensions in dict input.
    business_value: DimensionAssessment
    data_readiness: DimensionAssessment
    technical_feasibility: DimensionAssessment
    organizational_readiness: DimensionAssessment
    risk_manageability: DimensionAssessment


class ReadinessInput(ReadinessModel):
    schema_version: Literal["readiness_input.v1"]
    dimensions: ReadinessDimensions


class ReadinessWeights(ReadinessModel):
    business_value: Literal[25]
    data_readiness: Literal[25]
    technical_feasibility: Literal[20]
    organizational_readiness: Literal[15]
    risk_manageability: Literal[15]


class ReadinessResult(ReadinessModel):
    """Service output; external results must be recomputed, not trusted by shape."""

    schema_version: Literal["readiness_result.v1"]
    rubric_version: Literal["readiness_rubric.v1"]
    interpretation: Literal["heuristic_decision_support"]
    evidence_status: Literal["caller_supplied_unverified"]
    status: Literal["provisional", "insufficient_data"]
    dimensions: ReadinessDimensions
    weights_percent: ReadinessWeights
    # Coverage of scorable dimensions, not a readiness score or evidence confidence.
    scored_weight_percent: int = Field(ge=0, le=100)
    overall_score: float | None = Field(ge=0, le=100)
