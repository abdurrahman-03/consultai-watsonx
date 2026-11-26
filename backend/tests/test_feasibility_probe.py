import json

import pytest
from pydantic import ValidationError

from app.schemas.feasibility_probe import FeasibilityProbe


def valid_payload() -> dict:
    # Synthetic test fixture, not a collected Granite result.
    return {
        "ai_required": False,
        "recommended_approach": "deterministic_automation",
        "justification": "A fixed schedule and invoice-status rule are sufficient.",
        "missing_information": [],
    }


def test_accepts_complete_json_contract():
    result = FeasibilityProbe.model_validate_json(json.dumps(valid_payload()))
    assert result.ai_required is False
    assert result.missing_information == []


@pytest.mark.parametrize("content", [
    "not JSON",
    '```json\n{"ai_required": false}\n```',
    '{"ai_required": false}',
])
def test_rejects_malformed_or_incomplete_output(content):
    with pytest.raises(ValidationError):
        FeasibilityProbe.model_validate_json(content)


@pytest.mark.parametrize("change", [
    {"ai_required": "false"},
    {"recommended_approach": "magic"},
    {"justification": " "},
    {"missing_information": [" "]},
    {"invented_readiness_score": 95},
])
def test_rejects_wrong_types_empty_evidence_and_extra_fields(change):
    with pytest.raises(ValidationError):
        FeasibilityProbe.model_validate_json(json.dumps(valid_payload() | change))
