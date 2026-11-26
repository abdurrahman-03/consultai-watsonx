"""Business intake contract; optional omissions remain explicit unknowns."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

Industry = Literal[
    "Energy and Utilities", "Banking and Finance", "Healthcare", "Retail",
    "Manufacturing", "Government", "IT", "Logistics", "Other",
]
OptionalText = Annotated[str, StringConstraints(min_length=1, max_length=3000, pattern=r"\S")]


class AssessmentRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", revalidate_instances="always")

    schema_version: Literal["assessment_request.v1"]
    industry: Industry
    business_problem: str = Field(min_length=10, max_length=6000, pattern=r"\S")
    desired_outcome: str = Field(min_length=3, max_length=3000, pattern=r"\S")
    organization_size: OptionalText | None = None
    existing_technology: OptionalText | None = None
    available_data: Annotated[str, StringConstraints(min_length=1, max_length=5000, pattern=r"\S")] | None = None
    budget: OptionalText | None = None
    timeline: OptionalText | None = None
    regulatory_considerations: OptionalText | None = None
    current_operational_challenges: OptionalText | None = None
    constraints: OptionalText | None = None
    notes: OptionalText | None = None
