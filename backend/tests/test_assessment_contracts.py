"""Synthetic offline contract acceptance, not consulting-quality or IBM evidence."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from uuid import UUID

import pytest

from app.schemas.assessment import AssessmentReport
from app.services.report_service import (
    AssessmentRejected, build_assessment_report, parse_assessment_request,
)
from app.services.synthesis_validation import load_evidence
from scripts.sync_assessment_contracts import typescript_type

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "evaluation/fixtures"


def fixture(name):
    return json.loads((FIXTURES / name).read_text())


@pytest.fixture
def case():
    return fixture("assessment_no_ai.synthetic.json")


def build(case, *, policy="general", evidence=None):
    request = parse_assessment_request(json.dumps(case["request"]))
    return build_assessment_report(request, json.dumps(case["draft"]), policy=policy, architect_evidence=evidence)


def test_builds_no_ai_advisory_report_without_mutating_draft_or_intake(case):
    original = deepcopy(case)
    report = build(case)
    assert case == original
    assert report.schema_version == "assessment_report.v1"
    assert UUID(report.assessment_id).version == 4
    assert report.assessment_id != build(case).assessment_id
    assert report.report_status == "draft_requires_human_review"
    assert report.evidence_status == "advisory_unverified"
    assert report.execution_verification == "not_established_by_contract_validation"
    assert report.technical_assessment.recommended_approach == "deterministic_automation"
    assert report.business_analysis.ai_value_assessment.decision == "prefer_simpler_automation"
    assert report.ai_readiness.overall_score == 50
    assert report.ai_readiness.status == "provisional"
    assert report.architect_references == []
    assert report.request.business_problem == original["request"]["business_problem"]
    assert report.request.budget is None
    assert "readiness_input" not in report.model_dump()
    # Report JSON remains structurally valid, but this alone is not an acceptance gate.
    assert AssessmentReport.model_validate_json(report.model_dump_json()) == report


def test_insufficient_information_retains_null_scores_and_empty_findings():
    case = fixture("assessment_insufficient.synthetic.json")
    report = build(case)
    assert report.ai_readiness.overall_score is None
    assert report.ai_readiness.scored_weight_percent == 0
    assert report.ai_readiness.status == "insufficient_data"
    assert report.technical_assessment.architect_synthesis is None
    assert report.business_analysis.expected_benefits == []
    assert report.implementation_roadmap == []
    assert report.risk_assessment.overall_risk == "unknown"
    assert report.risk_assessment.formal_compliance_assessment == "not_performed"
    for dimension in report.ai_readiness.dimensions.model_dump().values():
        assert dimension["score"] is None
        assert dimension["missing_information"]


def test_partial_readiness_cannot_be_renormalized_in_report(case):
    unknown = fixture("assessment_insufficient.synthetic.json")["draft"]["readiness_input"]["dimensions"]
    case["draft"]["readiness_input"]["dimensions"]["data_readiness"] = unknown["data_readiness"]
    result = build(case).ai_readiness
    assert result.overall_score is None
    assert result.scored_weight_percent == 75
    assert result.status == "insufficient_data"


def test_request_preserves_text_and_defaults_only_unknown_optionals(case):
    case["request"]["notes"] = "  Preserve this supplied text.  "
    request = parse_assessment_request(json.dumps(case["request"]))
    assert request.notes == case["request"]["notes"]
    assert request.timeline is None
    assert build(case).request.model_dump() == request.model_dump()


@pytest.mark.parametrize("field", ["schema_version", "industry", "business_problem", "desired_outcome"])
def test_request_requires_core_fields(case, field):
    del case["request"][field]
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_request$"):
        build(case)


@pytest.mark.parametrize("field,value", [
    ("industry", "Unsupported industry"), ("industry", 123),
    ("business_problem", "short"), ("business_problem", "x" * 6001),
    ("desired_outcome", "  "), ("desired_outcome", None),
    ("available_data", ""), ("available_data", "x" * 5001),
    ("budget", 500), ("timeline", "\t"), ("notes", "x" * 3001),
    ("schema_version", "assessment_request.v2"), ("api_key", "SYNTHETIC_SECRET"),
])
def test_rejects_invalid_intake_without_coercion(case, field, value):
    case["request"][field] = value
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_request$"):
        build(case)


@pytest.mark.parametrize("content", [
    "not json", "[]", "{} trailing", '```json\n{}\n```', '{"x":1,"x":2}',
    '{"nested":{"score":0,"score":100}}', '{"x":NaN}', '{"x":Infinity}',
    '{"x":1e999}', '{"x":"\\ud800"}', '{"x":"\ud800"}', None,
])
def test_rejects_malformed_ambiguous_and_nonfinite_json_for_both_boundaries(case, content):
    request = parse_assessment_request(json.dumps(case["request"]))
    with pytest.raises(AssessmentRejected, match="^invalid_json$"):
        parse_assessment_request(content)
    with pytest.raises(AssessmentRejected, match="^invalid_json$"):
        build_assessment_report(request, content, policy="general")


def test_rejects_oversized_and_excessively_nested_documents():
    for content, code in ((" " * 256001, "document_too_large"),
                          ('{"x":' + "[" * 1500 + "0" + "]" * 1500 + "}", "invalid_json")):
        with pytest.raises(AssessmentRejected, match=f"^{code}$"):
            parse_assessment_request(content)


@pytest.mark.parametrize("field", [
    "executive_summary", "business_analysis", "technical_assessment", "risk_assessment",
    "implementation_roadmap", "recommendations", "assumptions", "missing_information",
    "limitations", "readiness_input", "schema_version",
])
def test_requires_report_sections_even_when_their_values_are_unknown(case, field):
    del case["draft"][field]
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_draft$"):
        build(case)


@pytest.mark.parametrize("field", [
    "assessment_id", "request", "ai_readiness", "overall_score", "report_status",
    "execution_verification", "agent_activity", "policy", "architect_references",
])
def test_model_cannot_supply_backend_owned_values_or_activity(case, field):
    case["draft"][field] = "invented"
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_draft$"):
        build(case)


def test_rejects_model_supplied_aggregate_inside_readiness(case):
    case["draft"]["readiness_input"]["overall_score"] = 100
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_draft$"):
        build(case)


@pytest.mark.parametrize("field", ["target", "alert_threshold"])
@pytest.mark.parametrize("section", ["business_analysis", "technical_assessment"])
def test_candidate_metrics_cannot_accept_numeric_targets(case, field, section):
    key = "business_kpis" if section == "business_analysis" else "technical_kpis"
    metric = deepcopy(case["draft"]["business_analysis"]["business_kpis"][0])
    metric[field] = 95
    case["draft"][section][key] = [metric]
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_draft$"):
        build(case)


def test_rejects_invented_delivery_estimates_and_formal_compliance(case):
    bad_estimate = deepcopy(case)
    bad_estimate["draft"]["implementation_roadmap"][0]["estimated_duration"] = "two weeks"
    bad_compliance = deepcopy(case)
    bad_compliance["draft"]["risk_assessment"]["formal_compliance_assessment"] = "compliant"
    for invalid in (bad_estimate, bad_compliance):
        with pytest.raises(AssessmentRejected, match="^invalid_assessment_draft$"):
            build(invalid)


def test_risk_rating_requires_non_model_support_and_remains_provisional(case):
    risk = case["draft"]["risk_assessment"]
    risk["overall_risk"] = "provisional_medium"
    with pytest.raises(AssessmentRejected):
        build(case)
    risk["evidence"] = [{"source_kind": "model_output", "reference": "synthetic://model",
                         "observation": "Synthetic generated judgment."}]
    with pytest.raises(AssessmentRejected):
        build(case)
    risk["evidence"][0]["source_kind"] = "user_statement"
    assert build(case).risk_assessment.overall_risk == "provisional_medium"


@pytest.mark.parametrize("section,code", [
    ("technical", "insufficient_information_has_technical_score"),
    ("business", "insufficient_information_has_business_score"),
])
def test_insufficient_information_cannot_have_a_dimension_rating(case, section, code):
    if section == "technical":
        case["draft"]["technical_assessment"]["feasibility"] = "insufficient_information"
    else:
        case["draft"]["business_analysis"]["ai_value_assessment"]["decision"] = "insufficient_information"
    with pytest.raises(AssessmentRejected, match=f"^{code}$"):
        build(case)


@pytest.fixture
def architect_case(case):
    # Compose existing synthetic source-validation fixtures. No execution is claimed.
    source = fixture("architect_synthesis_v2_valid.synthetic.json")
    facts = source["supplied_facts"]
    case["request"] = {
        "schema_version": "assessment_request.v1", "industry": facts["industry"],
        "business_problem": facts["business_problem"], "desired_outcome": facts["objectives"],
        "available_data": facts["available_data"],
    }
    case["draft"]["technical_assessment"]["architect_synthesis"] = source
    # Use unscored discovery dimensions for the synthetic invoice's unanswered gaps.
    case["draft"]["readiness_input"] = fixture("assessment_insufficient.synthetic.json")["draft"]["readiness_input"]
    case["draft"]["executive_summary"] = source["recommendation"]["rationale"]
    business = case["draft"]["business_analysis"]
    business.update(
        problem_summary=facts["business_problem"], objectives=[facts["objectives"]],
        stakeholders=[], requirements=[], expected_benefits=[], business_kpis=[],
    )
    technical = case["draft"]["technical_assessment"]
    technical.update(
        rationale=source["recommendation"]["rationale"], conditions=source["recommendation"]["conditions"],
        data_requirements=[item["description"] for item in source["proposed_requirements"]],
        recommended_technologies=[], architecture_components=[],
    )
    case["draft"]["risk_assessment"]["risks"] = []
    case["draft"]["risk_assessment"]["human_oversight"] = ["Review reminder eligibility before sending."]
    case["draft"]["risk_assessment"]["governance_recommendations"] = ["Confirm communication policy and payment-state ownership."]
    case["draft"]["implementation_roadmap"] = []
    case["draft"]["recommendations"] = source["recommendation"]["conditions"]
    for field in ("assumptions", "missing_information", "limitations"):
        case["draft"][field] = source[field]
    evidence = load_evidence((FIXTURES / "architect_synthesis_evidence.synthetic.json").read_text())
    return case, evidence


def test_embedded_synthesis_uses_existing_evidence_and_invoice_policy(architect_case):
    case, evidence = architect_case
    original = deepcopy(case)
    report = build(case, policy="invoice_reminders", evidence=evidence)
    assert report.technical_assessment.architect_synthesis.schema_version == "architect_synthesis.v2"
    assert report.execution_verification == "not_established_by_contract_validation"
    assert report.ai_readiness.overall_score is None
    assert len(report.architect_references) == 3
    assert report.architect_references[0].quote == evidence.output.assessment["rationale"]
    assert case == original


def test_synthesis_without_separate_record_is_rejected(architect_case):
    case, _ = architect_case
    with pytest.raises(AssessmentRejected, match="^missing_architect_evidence$"):
        build(case)


def test_omitting_synthesis_cannot_bypass_invoice_policy(case):
    with pytest.raises(AssessmentRejected, match="^invoice_policy_requires_architect_synthesis$"):
        build(case, policy="invoice_reminders")


def test_supplied_record_cannot_be_silently_dropped(case, architect_case):
    _, evidence = architect_case
    case = fixture("assessment_no_ai.synthetic.json")
    with pytest.raises(AssessmentRejected, match="^unused_architect_evidence$"):
        build(case, evidence=evidence)


def test_different_source_invocation_is_rejected(architect_case):
    case, evidence = architect_case
    case["draft"]["technical_assessment"]["architect_synthesis"]["granite_findings"]["invocation_id"] = "22222222-2222-4222-8222-222222222222"
    with pytest.raises(AssessmentRejected, match="^tool_reference_mismatch$"):
        build(case, evidence=evidence)


@pytest.mark.parametrize("field", ["industry", "business_problem", "desired_outcome", "available_data", "constraints"])
def test_tool_arguments_must_match_actual_request(architect_case, field):
    case, evidence = architect_case
    case["request"][field] = "IT" if field == "industry" else "Changed supplied business context"
    with pytest.raises(AssessmentRejected, match="^architect_request_mismatch$"):
        build(case, evidence=evidence)


def test_missing_invoice_safeguards_still_fail_existing_policy(architect_case):
    case, evidence = architect_case
    case["draft"]["technical_assessment"]["architect_synthesis"]["operational_safeguards"] = []
    with pytest.raises(AssessmentRejected, match="^incomplete_invoice_safeguards$"):
        build(case, policy="invoice_reminders", evidence=evidence)


def test_changed_architect_conclusion_requires_explanation(architect_case):
    case, evidence = architect_case
    technical = case["draft"]["technical_assessment"]
    technical["recommended_approach"] = "no_change"
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_draft$"):
        build(case, evidence=evidence)
    technical["architect_disagreements"] = ["Synthetic reviewer recommends retaining the current workflow pending discovery."]
    assert build(case, evidence=evidence).technical_assessment.recommended_approach == "no_change"


def test_unknown_policy_is_rejected(case):
    with pytest.raises(AssessmentRejected, match="^unknown_validation_policy$"):
        build(case, policy="model_chosen_policy")


def test_revalidates_mutated_request_and_redacts_private_content(case, caplog, capsys):
    request = parse_assessment_request(json.dumps(case["request"]))
    request.industry = "SYNTHETIC_PRIVATE_CLIENT_DATA"
    with pytest.raises(AssessmentRejected, match="^invalid_assessment_request$") as caught:
        build_assessment_report(request, json.dumps(case["draft"]), policy="general")
    assert caught.value.__suppress_context__
    assert "SYNTHETIC_PRIVATE_CLIENT_DATA" not in str(caught.value) + caplog.text
    assert "SYNTHETIC_PRIVATE_CLIENT_DATA" not in str(capsys.readouterr())


def test_generated_contracts_are_current():
    result = subprocess.run([sys.executable, str(ROOT / "scripts/sync_assessment_contracts.py"), "--check"],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("schema", [
    {"oneOf": [{"type": "string"}]}, {"$ref": "https://invalid.example/schema"},
    {"type": "object", "additionalProperties": True}, {"type": "unsupported"},
])
def test_type_generator_rejects_unsupported_schema_forms(schema):
    with pytest.raises(ValueError):
        typescript_type(schema)


def test_readiness_types_express_score_and_empty_gap_correlation():
    from app.schemas.readiness import DimensionAssessment
    rendered = typescript_type(DimensionAssessment.model_json_schema())
    assert '"score": null;' in rendered
    assert '"score": 0 | 25 | 50 | 75 | 100;' in rendered
    assert '"missing_information": [];' in rendered
