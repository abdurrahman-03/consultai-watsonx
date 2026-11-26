"""Offline deterministic arithmetic; no inference, credential loading or I/O."""

from types import MappingProxyType

from pydantic import ValidationError

from app.schemas.readiness import ReadinessInput, ReadinessResult, ReadinessWeights

WEIGHTS_PERCENT = MappingProxyType({
    "business_value": 25,
    "data_readiness": 25,
    "technical_feasibility": 20,
    "organizational_readiness": 15,
    "risk_manageability": 15,
})


class ReadinessRejected(ValueError):
    """Static error only: do not expose business inputs in validation diagnostics."""


def calculate_readiness_score(payload: dict[str, object]) -> ReadinessResult:
    """Validate caller-assigned anchors and apply the fixed, versioned rubric.

    Accept a Python dict, not raw model JSON or a preconstructed Pydantic object.
    A future API/tool boundary must parse JSON strictly before calling this service.
    Evidence truth and the appropriateness of chosen anchors need human review.
    """
    if not isinstance(payload, dict):
        raise ReadinessRejected("invalid_readiness_input")
    try:
        assessment = ReadinessInput.model_validate(payload)
    except ValidationError:
        raise ReadinessRejected("invalid_readiness_input") from None

    scored_weight = 0
    weighted_sum = 0
    for name, weight in WEIGHTS_PERCENT.items():
        dimension = getattr(assessment.dimensions, name)
        if dimension.score is not None:
            scored_weight += weight
            weighted_sum += dimension.score * weight

    complete = scored_weight == 100
    return ReadinessResult(
        schema_version="readiness_result.v1",
        rubric_version="readiness_rubric.v1",
        interpretation="heuristic_decision_support",
        evidence_status="caller_supplied_unverified",
        status="provisional" if complete else "insufficient_data",
        dimensions=assessment.dimensions,
        weights_percent=ReadinessWeights.model_validate(dict(WEIGHTS_PERCENT)),
        scored_weight_percent=scored_weight,
        # Integer products, a fixed denominator, and quarter-point increments:
        # no rounding policy, imputation, subtotal score or renormalization.
        overall_score=weighted_sum / 100 if complete else None,
    )
