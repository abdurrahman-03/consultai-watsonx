"""Small structured-output contract for the first live IBM integration gate."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class FeasibilityProbe(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    ai_required: bool
    recommended_approach: Literal[
        "deterministic_automation", "traditional_ml", "generative_ai",
        "hybrid", "insufficient_information",
    ]
    justification: Annotated[str, StringConstraints(strip_whitespace=True, min_length=10, max_length=2000)]
    missing_information: list[NonEmptyText] = Field(max_length=20)
