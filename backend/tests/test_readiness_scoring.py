"""Synthetic rubric cases only; these are not client or IBM execution evidence."""

from copy import deepcopy
from itertools import product
import json

import pytest

from app.schemas.readiness import DimensionAssessment, ReadinessInput
from app.services.readiness_scoring import ReadinessRejected, calculate_readiness_score

NAMES = (
    "business_value", "data_readiness", "technical_feasibility",
    "organizational_readiness", "risk_manageability",
)


def rated(score):
    return {
        "score": score,
        "justification": "Synthetic reviewer judgment against the dimension's rubric anchor.",
        "evidence": [{
            "source_kind": "document",
            "reference": "synthetic://review-notes/section-1",
            "observation": "Synthetic supporting observation; not a collected client record.",
        }],
        "missing_information": [],
    }


def unknown():
    return {
        "score": None,
        "justification": "The material criteria cannot yet be assessed.",
        "evidence": [],
        "missing_information": ["Obtain the source information for this dimension."],
    }


@pytest.fixture
def payload():
    return {
        "schema_version": "readiness_input.v1",
        "dimensions": dict(zip(NAMES, map(rated, (75, 50, 100, 25, 50)), strict=True)),
    }


def test_fixed_weighted_score_and_provenance_without_mutation(payload):
    original = deepcopy(payload)
    result = calculate_readiness_score(payload)
    # 18.75 + 12.5 + 20 + 3.75 + 7.5 = 62.5
    assert result.overall_score == 62.5
    assert result.status == "provisional"
    assert result.scored_weight_percent == 100
    assert result.weights_percent.model_dump() == dict(zip(NAMES, (25, 25, 20, 15, 15)))
    assert result.evidence_status == "caller_supplied_unverified"
    assert result.interpretation == "heuristic_decision_support"
    assert result.rubric_version == "readiness_rubric.v1"
    assert result.schema_version == "readiness_result.v1"
    assert result.dimensions.model_dump() == original["dimensions"]
    assert payload == original


@pytest.mark.parametrize("score", [0, 25, 50, 75, 100])
def test_uniform_anchors_including_evidenced_zero(payload, score):
    payload["dimensions"] = {name: rated(score) for name in NAMES}
    result = calculate_readiness_score(payload)
    assert result.overall_score == score
    assert result.status == "provisional"
    assert result.scored_weight_percent == 100


def test_every_missing_dimension_combination_keeps_fixed_denominator(payload):
    for missing in product((False, True), repeat=5):
        case = deepcopy(payload)
        for name, absent in zip(NAMES, missing, strict=True):
            if absent:
                case["dimensions"][name] = unknown()
        result = calculate_readiness_score(case)
        expected_coverage = sum(w for w, absent in zip((25, 25, 20, 15, 15), missing) if not absent)
        assert result.scored_weight_percent == expected_coverage
        assert result.overall_score == (None if any(missing) else 62.5)
        assert result.status == ("insufficient_data" if any(missing) else "provisional")
        if all(missing):
            assert json.loads(result.model_dump_json())["overall_score"] is None


def test_inconclusive_evidence_can_be_retained_without_a_rating(payload):
    dimension = rated(None)
    dimension["missing_information"] = ["Resolve contradictory data-access statements."]
    payload["dimensions"]["data_readiness"] = dimension
    result = calculate_readiness_score(payload)
    assert result.overall_score is None
    assert result.scored_weight_percent == 75
    assert result.dimensions.data_readiness.evidence[0].reference == "synthetic://review-notes/section-1"


@pytest.mark.parametrize("score", [-1, 1, 49, 101, True, False, 50.0, "50", float("nan"), float("inf")])
def test_rejects_non_anchor_and_coerced_scores(payload, score):
    payload["dimensions"]["business_value"]["score"] = score
    with pytest.raises(ReadinessRejected, match="^invalid_readiness_input$"):
        calculate_readiness_score(payload)


@pytest.mark.parametrize("score", [0, 100])
def test_scores_require_evidence_even_at_extremes(payload, score):
    dimension = payload["dimensions"]["technical_feasibility"]
    dimension["score"] = score
    dimension["evidence"] = []
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


def test_model_output_alone_cannot_substantiate_rating(payload):
    dimension = payload["dimensions"]["technical_feasibility"]
    dimension["evidence"][0]["source_kind"] = "model_output"
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)
    dimension["evidence"].append({
        "source_kind": "user_statement", "reference": "synthetic://client/intake",
        "observation": "Synthetic client states the interface was tested; still unverified here.",
    })
    assert calculate_readiness_score(payload).status == "provisional"


def test_all_user_statements_remain_unverified_even_at_full_coverage(payload):
    for dimension in payload["dimensions"].values():
        dimension["evidence"][0]["source_kind"] = "user_statement"
    result = calculate_readiness_score(payload)
    assert result.status == "provisional"
    assert result.evidence_status == "caller_supplied_unverified"
    assert result.scored_weight_percent == 100


@pytest.mark.parametrize("scored", [False, True])
def test_unknown_requires_a_gap_and_rating_requires_resolving_gaps(payload, scored):
    dimension = rated(50) if scored else unknown()
    dimension["missing_information"] = ["Material unresolved question."] if scored else []
    payload["dimensions"]["risk_manageability"] = dimension
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


@pytest.mark.parametrize("field", ["score", "justification", "evidence", "missing_information"])
def test_dimension_fields_are_required(payload, field):
    del payload["dimensions"]["business_value"][field]
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


@pytest.mark.parametrize("field", ["source_kind", "reference", "observation"])
def test_evidence_fields_are_required(payload, field):
    del payload["dimensions"]["business_value"]["evidence"][0][field]
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


@pytest.mark.parametrize("field", ["reference", "observation", "justification"])
@pytest.mark.parametrize("text", ["", "  \n\t", "x" * 2001])
def test_rejects_blank_or_oversized_supporting_text(payload, field, text):
    dimension = payload["dimensions"]["business_value"]
    target = dimension if field == "justification" else dimension["evidence"][0]
    target[field] = text
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


@pytest.mark.parametrize("name", NAMES)
def test_cannot_omit_a_dimension(payload, name):
    del payload["dimensions"][name]
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


@pytest.mark.parametrize("extra", ["weights_percent", "overall_score", "status", "rubric_version"])
def test_caller_cannot_supply_computed_values(payload, extra):
    payload[extra] = 100
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


def test_rejects_unrecognized_versions_dimensions_and_nested_fields(payload):
    changes = [
        lambda p: p.update(schema_version="readiness_input.v2"),
        lambda p: p["dimensions"].update(extra_dimension=rated(100)),
        lambda p: p["dimensions"]["business_value"].update(weight=100),
        lambda p: p["dimensions"]["business_value"]["evidence"][0].update(verified=True),
        lambda p: p["dimensions"]["business_value"]["evidence"][0].update(source_kind="verified"),
        lambda p: p["dimensions"]["business_value"].update(evidence=[rated(50)["evidence"][0]] * 9),
    ]
    for change in changes:
        case = deepcopy(payload)
        change(case)
        with pytest.raises(ReadinessRejected):
            calculate_readiness_score(case)


def test_service_rejects_model_objects_raw_json_and_previous_results(payload):
    for unsupported in (ReadinessInput.model_validate(payload), json.dumps(payload), None,
                        calculate_readiness_score(payload).model_dump()):
        with pytest.raises(ReadinessRejected):
            calculate_readiness_score(unsupported)


def test_nested_preconstructed_models_cannot_bypass_evidence_checks(payload):
    invalid = rated(100)
    invalid["evidence"] = []
    payload["dimensions"]["business_value"] = DimensionAssessment.model_construct(**invalid)
    with pytest.raises(ReadinessRejected):
        calculate_readiness_score(payload)


def test_error_does_not_echo_sensitive_business_content(payload, caplog, capsys):
    marker = "SYNTHETIC_PRIVATE_CLIENT_CONTENT"
    payload["dimensions"]["business_value"]["score"] = marker
    with pytest.raises(ReadinessRejected) as caught:
        calculate_readiness_score(payload)
    assert str(caught.value) == "invalid_readiness_input"
    assert caught.value.__suppress_context__
    assert marker not in caplog.text
    captured = capsys.readouterr()
    assert marker not in captured.out + captured.err


def test_published_dimension_schema_exposes_existing_cross_field_rules():
    # Check generated constraints, not a claim of third-party schema validation.
    schema = DimensionAssessment.model_json_schema()
    unscored, scored = schema["anyOf"]
    for branch in (unscored, scored):
        assert branch["additionalProperties"] is False
        assert set(branch["required"]) == {"score", "justification", "evidence", "missing_information"}
        assert branch["properties"]["evidence"]["items"]["$ref"] == "#/$defs/ReadinessEvidence"
    assert unscored["properties"]["score"] == {"type": "null"}
    assert unscored["properties"]["missing_information"]["minItems"] == 1
    assert scored["properties"]["score"]["enum"] == [0, 25, 50, 75, 100]
    assert scored["properties"]["score"]["type"] == "integer"
    assert scored["properties"]["missing_information"]["maxItems"] == 0
    evidence = scored["properties"]["evidence"]
    assert evidence["minItems"] == 1
    assert evidence["contains"]["required"] == ["source_kind"]
    assert evidence["contains"]["properties"]["source_kind"]["enum"] == [
        "user_statement", "document", "system_record",
    ]
