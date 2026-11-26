"""Synthetic child-result matching; no native agents are imported or executed."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from app.services.collaboration_validation import (
    CollaborationRejected, build_collaborative_report, validate_specialist_response,
)
from app.services.report_service import parse_assessment_request
from app.services.synthesis_validation import load_evidence

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "evaluation/fixtures"


def load(name):
    return json.loads((FIXTURES / name).read_text())


@pytest.fixture
def records():
    # These are composed synthetic objects, not claimed collected call transcripts.
    draft = load("assessment_insufficient.synthetic.json")["draft"]
    architect = load("architect_synthesis_v2_valid.synthetic.json")
    facts = architect["supplied_facts"]
    request = parse_assessment_request(json.dumps({
        "schema_version": "assessment_request.v1", "industry": facts["industry"],
        "business_problem": facts["business_problem"], "desired_outcome": facts["objectives"],
        "available_data": facts["available_data"],
    }))
    business = draft["business_analysis"]
    business["problem_summary"] = facts["business_problem"]
    business["objectives"] = [facts["objectives"]]
    business["ai_value_assessment"] = {
        "decision": "prefer_simpler_automation", "rationale": architect["recommendation"]["rationale"],
    }
    technical = draft["technical_assessment"]
    technical.update(
        recommended_approach="deterministic_automation", feasibility="conditionally_feasible",
        rationale=architect["recommendation"]["rationale"],
        conditions=architect["recommendation"]["conditions"], architect_synthesis=deepcopy(architect),
    )
    dimensions = draft["readiness_input"]["dimensions"]
    business_record = {
        "schema_version": "business_analysis.v1", "business_analysis": deepcopy(business),
        "business_value": deepcopy(dimensions["business_value"]),
        "organizational_readiness": deepcopy(dimensions["organizational_readiness"]),
        "assumptions": [], "missing_information": ["Confirm baseline and sponsor."],
        "limitations": ["Synthetic advisory contribution, no client-system verification."],
    }
    risk_record = {
        "schema_version": "risk_analysis.v1", "risk_assessment": deepcopy(draft["risk_assessment"]),
        "risk_manageability": deepcopy(dimensions["risk_manageability"]),
        "assumptions": [], "missing_information": ["Confirm controls and accountability."],
        "limitations": ["Synthetic risk contribution; no compliance assessment performed."],
    }
    evidence = load_evidence((FIXTURES / "architect_synthesis_evidence.synthetic.json").read_text())
    return {
        "request": request, "draft": draft, "business": business_record,
        "risk": risk_record, "architect": architect, "evidence": evidence,
    }


def build(records, **overrides):
    arguments = {
        "business_json": json.dumps(records["business"]),
        "architect_json": json.dumps(records["architect"]),
        "risk_json": json.dumps(records["risk"]),
        "architect_evidence": records["evidence"], "policy": "invoice_reminders",
    }
    arguments.update(overrides)
    return build_collaborative_report(records["request"], json.dumps(records["draft"]), **arguments)


def test_matching_separate_synthetic_records_build_advisory_report_without_upgrading_provenance(records):
    original = deepcopy(records)
    report = build(records)
    assert report.schema_version == "assessment_report.v1"
    assert report.ai_readiness.overall_score is None
    assert report.ai_readiness.status == "insufficient_data"
    assert report.execution_verification == "not_established_by_contract_validation"
    assert report.report_status == "draft_requires_human_review"
    assert report.evidence_status == "advisory_unverified"
    assert len(report.architect_references) == 3
    assert records == original


@pytest.mark.parametrize("role,key", [("business_analyst", "business"), ("risk_analyst", "risk")])
def test_specialist_schema_accepts_unknowns_and_retains_source(records, role, key):
    result = validate_specialist_response(json.dumps(records[key]), role=role)
    assert result.model_dump() == records[key]


@pytest.mark.parametrize("field", ["business_json", "architect_json", "risk_json"])
def test_cannot_build_without_each_separate_record(records, field):
    with pytest.raises(CollaborationRejected, match="^missing_specialist_record$"):
        build(records, **{field: None})


def test_architect_record_requires_separate_tool_evidence(records):
    with pytest.raises(CollaborationRejected, match="^missing_architect_evidence$"):
        build(records, architect_evidence=None)


@pytest.mark.parametrize("section,key,code", [
    ("business_analysis", "problem_summary", "business_contribution_mismatch"),
    ("risk_assessment", "rationale", "risk_contribution_mismatch"),
])
def test_lead_cannot_rewrite_retained_specialist_sections(records, section, key, code):
    records["draft"][section][key] = "Changed in consolidation without retaining the specialist section."
    with pytest.raises(CollaborationRejected, match=f"^{code}$"):
        build(records)


@pytest.mark.parametrize("dimension", ["business_value", "organizational_readiness", "risk_manageability"])
def test_lead_cannot_silently_change_specialist_readiness_inputs(records, dimension):
    records["draft"]["readiness_input"]["dimensions"][dimension]["justification"] = "Changed judgment."
    with pytest.raises(CollaborationRejected, match="^specialist_readiness_mismatch$"):
        build(records)


def test_lead_cannot_reconstruct_a_different_architect_response(records):
    records["draft"]["technical_assessment"]["architect_synthesis"]["limitations"].append("Additional lead-authored text.")
    with pytest.raises(CollaborationRejected, match="^architect_contribution_mismatch$"):
        build(records)


def test_actual_source_mismatch_is_still_rejected(records):
    records["architect"]["granite_findings"]["invocation_id"] = "22222222-2222-4222-8222-222222222222"
    with pytest.raises(CollaborationRejected, match="^tool_reference_mismatch$"):
        build(records)


def test_actual_request_matching_is_still_enforced(records):
    records["request"].business_problem = "A completely different actual user business problem."
    with pytest.raises(CollaborationRejected, match="^architect_request_mismatch$"):
        build(records)


def test_general_policy_cannot_omit_architect_in_collaborative_acceptance(records):
    records["draft"]["technical_assessment"]["architect_synthesis"] = None
    with pytest.raises(CollaborationRejected, match="^architect_contribution_mismatch$"):
        build(records, policy="general")


def test_legacy_architect_evidence_remains_valid_only_outside_current_collaboration(records):
    legacy = (FIXTURES / "architect_synthesis_valid.synthetic.json").read_text()
    with pytest.raises(CollaborationRejected, match="^unsupported_collaboration_architect_version$"):
        build(records, architect_json=legacy)


@pytest.mark.parametrize("content", [
    "{} extra", '```json\n{}\n```', '{"x":1,"x":2}',
    '{"x":NaN}', '{"x":1e999}', '{"x":"\\ud800"}', "[]",
])
def test_specialist_json_boundaries_reject_ambiguous_or_malformed_output(content):
    with pytest.raises(CollaborationRejected, match="^invalid_json$"):
        validate_specialist_response(content, role="business_analyst")


@pytest.mark.parametrize("field,value", [
    ("overall_score", 100), ("invocation_id", "invented"), ("tools_called", ["Granite"]),
])
def test_specialists_cannot_supply_totals_or_runtime_claim_fields(records, field, value):
    records["business"][field] = value
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build(records)


def test_readiness_cannot_use_only_generated_findings(records):
    records["business"]["business_value"] = {
        "score": 100, "justification": "A synthetic generated opinion cannot establish readiness.",
        "evidence": [{"source_kind": "model_output", "reference": "synthetic://output",
                      "observation": "An agent recommends proceeding."}], "missing_information": [],
    }
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build(records)


def failure():
    return {
        "schema_version": "consulting_failure.v1", "status": "error", "stage": "solution_architect",
        "code": "architect_tool_failure", "retryable": False,
    }


def test_explicit_lead_failure_cannot_be_accepted_even_without_child_records(records):
    records["draft"] = failure()
    with pytest.raises(CollaborationRejected, match="^collaboration_reported_failure$"):
        build(records, business_json=None, architect_json=None, risk_json=None)


@pytest.mark.parametrize("retryable", [0, True, "false", None])
def test_failure_requires_literal_boolean_false(records, retryable):
    records["draft"] = failure()
    records["draft"]["retryable"] = retryable
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build(records)


def test_unknown_specialist_role_is_rejected():
    with pytest.raises(CollaborationRejected, match="^unknown_specialist_role$"):
        validate_specialist_response("{}", role="invented_specialist")


def test_invalid_private_output_is_not_exposed(records, capsys, caplog):
    records["risk"]["risk_manageability"]["score"] = "SYNTHETIC_PRIVATE_INFORMATION"
    with pytest.raises(CollaborationRejected) as caught:
        build(records)
    assert str(caught.value) == "invalid_collaboration_schema"
    assert caught.value.__suppress_context__
    assert "SYNTHETIC_PRIVATE_INFORMATION" not in str(caught.value) + str(capsys.readouterr()) + caplog.text


def test_collaboration_schema_prompt_and_rubric_generation_is_current():
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/sync_collaboration_contracts.py"), "--check"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr


# Retained execution evidence: preserve failures, never normalize them to pass.
RESULTS = ROOT / "evaluation/results"
COLLECTED = "retail_invoice_collaboration_01"


def collected_json(suffix):
    return json.loads((RESULTS / f"{COLLECTED}_{suffix}.json").read_text())


def test_collected_draft_rejects_extra_business_metadata_without_repair():
    from pydantic import ValidationError
    from app.schemas.assessment import AssessmentDraft
    draft = collected_json("response")
    original = deepcopy(draft)
    with pytest.raises(ValidationError) as caught:
        AssessmentDraft.model_validate(draft)
    assert {(tuple(error["loc"]), error["type"]) for error in caught.value.errors()} == {
        (("business_analysis", field), "extra_forbidden")
        for field in ("assumptions", "missing_information", "limitations")
    }
    assert draft == original


def test_collected_child_results_pass_their_own_contracts_and_architect_policy():
    from app.services.synthesis_validation import validate_synthesis
    for role, suffix in (("business_analyst", "business_response"), ("risk_analyst", "risk_response")):
        content = (RESULTS / f"{COLLECTED}_{suffix}.json").read_text()
        validate_specialist_response(content, role=role)
    evidence = load_evidence((RESULTS / f"{COLLECTED}_tool.json").read_text())
    architect = validate_synthesis(
        (RESULTS / f"{COLLECTED}_architect_response.json").read_text(), evidence,
        policy="invoice_reminders",
    )
    assert architect.model_dump() == collected_json("response")["technical_assessment"]["architect_synthesis"]


def test_collected_lead_readiness_is_unscored_but_alters_retained_specialist_objects():
    from app.services.readiness_scoring import calculate_readiness_score
    draft = collected_json("response")
    result = calculate_readiness_score(draft["readiness_input"])
    assert result.overall_score is None
    assert result.status == "insufficient_data"
    assert result.scored_weight_percent == 0
    # Semantic similarity is not exact retention; the validator must not repair it.
    business = collected_json("business_response")
    risk = collected_json("risk_response")
    dimensions = draft["readiness_input"]["dimensions"]
    assert dimensions["business_value"] != business["business_value"]
    assert dimensions["organizational_readiness"] != business["organizational_readiness"]
    assert dimensions["risk_manageability"] != risk["risk_manageability"]
    assert draft["risk_assessment"] == risk["risk_assessment"]


def test_collected_collaboration_is_not_accepted_despite_valid_children_and_tool():
    request = parse_assessment_request((RESULTS / f"{COLLECTED}_request.json").read_text())
    evidence = load_evidence((RESULTS / f"{COLLECTED}_tool.json").read_text())
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_collaborative_report(
            request, (RESULTS / f"{COLLECTED}_response.json").read_text(),
            business_json=(RESULTS / f"{COLLECTED}_business_response.json").read_text(),
            architect_json=(RESULTS / f"{COLLECTED}_architect_response.json").read_text(),
            risk_json=(RESULTS / f"{COLLECTED}_risk_response.json").read_text(),
            architect_evidence=evidence, policy="invoice_reminders",
        )


def test_retained_trace_extract_correlates_actual_child_tool_and_original_request_records():
    import hashlib
    snapshot = collected_json("trace_extract")
    assert snapshot["environment"] == "draft"
    assert snapshot["pagination"]["meta"]["cursor"] is None
    assert snapshot["pagination"]["data_count"] == 83
    assert snapshot["original_request"] == collected_json("request")
    tool = collected_json("tool")
    assert snapshot["tool_record"] == {"input": tool["input"], "output": tool["output"]}
    for role in ("business", "architect", "risk"):
        assert snapshot["child_outputs"][role] == collected_json(f"{role}_response")
    names = {item.get("child_identity", {}).get("current_agent") for item in snapshot["observations"]}
    assert {"business_analyst", "Untitled_Agent_1_8781x2", "risk_analyst"} <= names
    assert hashlib.sha256((RESULTS / f"{COLLECTED}_response.json").read_bytes()).hexdigest() == (
        "963a38261c67c057283d6fcd14856249d074114dd0ec88790a55979081e10b69"
    )


@pytest.fixture
def reference_draft():
    return load("consulting_draft_v2.synthetic.json")


def build_v2(records, draft, **overrides):
    arguments = {
        "business_json": json.dumps(records["business"]),
        "architect_json": json.dumps(records["architect"]),
        "risk_json": json.dumps(records["risk"]),
        "architect_evidence": records["evidence"], "policy": "invoice_reminders",
    }
    arguments.update(overrides)
    return build_collaborative_report(records["request"], json.dumps(draft), **arguments)


def test_v2_resolves_actual_sections_dimensions_and_metadata_without_mutating_sources(records, reference_draft):
    before = deepcopy((records, reference_draft))
    report = build_v2(records, reference_draft)
    assert report.schema_version == "assessment_report.v2"
    assert report.business_analysis.model_dump() == records["business"]["business_analysis"]
    assert report.risk_assessment.model_dump() == records["risk"]["risk_assessment"]
    assert report.technical_assessment.architect_synthesis.model_dump() == records["architect"]
    dimensions = report.ai_readiness.dimensions.model_dump()
    assert dimensions["business_value"] == records["business"]["business_value"]
    assert dimensions["organizational_readiness"] == records["business"]["organizational_readiness"]
    assert dimensions["risk_manageability"] == records["risk"]["risk_manageability"]
    assert dimensions["data_readiness"] == reference_draft["readiness_inputs"]["data_readiness"]
    assert dimensions["technical_feasibility"] == reference_draft["readiness_inputs"]["technical_feasibility"]
    for role, source in (
        ("lead", reference_draft), ("business_analyst", records["business"]),
        ("solution_architect", records["architect"]), ("risk_analyst", records["risk"]),
    ):
        for field in ("assumptions", "missing_information", "limitations"):
            assert getattr(getattr(report.metadata_by_source, role), field) == source[field]
    assert report.ai_readiness.overall_score is None
    assert report.ai_readiness.status == "insufficient_data"
    assert report.report_status == "draft_requires_human_review"
    assert report.execution_verification == "not_established_by_contract_validation"
    assert len(report.architect_references) == 3
    assert (records, reference_draft) == before


def synthetic_rating(score):
    return {
        "score": score, "justification": "Synthetic rubric judgment for wiring/arithmetic verification only.",
        "evidence": [{"source_kind": "document", "reference": "synthetic://rubric/notes",
                      "observation": "Fictional supporting record; no actual client validation."}],
        "missing_information": [],
    }


def test_v2_uses_fixed_weights_with_ratings_from_the_correct_sources(records, reference_draft):
    records["business"]["business_value"] = synthetic_rating(75)
    records["business"]["organizational_readiness"] = synthetic_rating(25)
    records["risk"]["risk_manageability"] = synthetic_rating(50)
    reference_draft["readiness_inputs"]["data_readiness"] = synthetic_rating(50)
    reference_draft["readiness_inputs"]["technical_feasibility"] = synthetic_rating(100)
    report = build_v2(records, reference_draft)
    assert report.ai_readiness.overall_score == 62.5
    assert report.ai_readiness.status == "provisional"
    assert report.ai_readiness.scored_weight_percent == 100
    assert report.ai_readiness.evidence_status == "caller_supplied_unverified"


@pytest.mark.parametrize("name,value", [
    ("business", "risk_analyst:risk_analysis.v1"),
    ("architect", "solution_architect:architect_synthesis.v2"),
    ("risk", "risk_analyst:risk_analysis.v2"),
    ("business", {"role": "business_analyst", "index": 0}),
])
def test_v2_rejects_wrong_role_version_or_reference_shape(records, reference_draft, name, value):
    reference_draft["contribution_references"][name] = value
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_v2(records, reference_draft)


@pytest.mark.parametrize("name", ["business", "architect", "risk"])
def test_v2_requires_every_reference_and_separate_child_record(records, reference_draft, name):
    missing_ref = deepcopy(reference_draft)
    del missing_ref["contribution_references"][name]
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_v2(records, missing_ref)
    with pytest.raises(CollaborationRejected, match="^missing_specialist_record$"):
        build_v2(records, reference_draft, **{name + "_json": None})


@pytest.mark.parametrize("field", [
    "business_analysis", "risk_assessment", "readiness_input", "assessment_id", "ai_readiness",
])
def test_v2_rejects_copied_sections_and_application_owned_fields(records, reference_draft, field):
    reference_draft[field] = {}
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_v2(records, reference_draft)


@pytest.mark.parametrize("dimension", ["business_value", "organizational_readiness", "risk_manageability"])
def test_v2_cannot_override_child_readiness_inputs(records, reference_draft, dimension):
    reference_draft["readiness_inputs"][dimension] = synthetic_rating(100)
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_v2(records, reference_draft)


def test_v2_cannot_embed_or_rewrite_the_architect_source(records, reference_draft):
    reference_draft["technical_assessment"]["architect_synthesis"] = records["architect"]
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_v2(records, reference_draft)


@pytest.mark.parametrize("source,argument,code", [
    ("business", "business_json", "invalid_business_contribution"),
    ("risk", "risk_json", "invalid_risk_contribution"),
])
def test_v2_preflights_invalid_child_json_before_composition(records, reference_draft, source, argument, code):
    before = deepcopy(reference_draft)
    with pytest.raises(CollaborationRejected, match=f"^{code}$"):
        build_v2(records, reference_draft, **{argument: '{"score":0,"score":100}'})
    assert reference_draft == before


def test_v2_retained_run_02_risk_rating_with_six_gaps_is_rejected_without_repair(records, reference_draft):
    raw = (RESULTS / "retail_invoice_collaboration_02_risk_response.json").read_text()
    original = json.loads(raw)
    assert original["risk_manageability"]["score"] == 25
    assert len(original["risk_manageability"]["missing_information"]) == 6
    with pytest.raises(CollaborationRejected, match="^invalid_risk_contribution$"):
        build_v2(records, reference_draft, risk_json=raw)
    assert json.loads(raw) == original
    assert (RESULTS / "retail_invoice_collaboration_02_risk_response.json").read_text() == raw


def test_v2_retained_run_03_business_rating_with_three_gaps_is_rejected_without_repair(records, reference_draft):
    path = RESULTS / "retail_invoice_collaboration_03_business_response.json"
    raw = path.read_text()
    original = json.loads(raw)
    assert original["business_value"]["score"] == 75
    assert len(original["business_value"]["missing_information"]) == 3
    with pytest.raises(CollaborationRejected, match="^invalid_business_contribution$"):
        build_v2(records, reference_draft, business_json=raw)
    assert path.read_text() == raw


def test_v2_preflight_does_not_replace_invalid_child_with_a_valid_lead_claim(records, reference_draft):
    records["risk"]["risk_manageability"]["score"] = 25
    # Even a malformed reference cannot hide an invalid actual contribution.
    reference_draft["contribution_references"]["risk"] = "invented"
    with pytest.raises(CollaborationRejected, match="^invalid_risk_contribution$"):
        build_v2(records, reference_draft)
    assert records["risk"]["risk_manageability"]["score"] == 25
    assert records["risk"]["risk_manageability"]["missing_information"]


@pytest.mark.parametrize("field", ["assumptions", "missing_information", "limitations"])
def test_v2_retains_bounded_per_source_metadata_above_old_flat_limits(records, reference_draft, field):
    reference_draft[field] = [f"Synthetic lead item {i}" for i in range(12)]
    records["business"][field] = [f"Synthetic business item {i}" for i in range(12)]
    before = deepcopy(records)
    report = build_v2(records, reference_draft)
    assert getattr(report.metadata_by_source.lead, field) == reference_draft[field]
    assert getattr(report.metadata_by_source.business_analyst, field) == records["business"][field]
    assert records == before


def test_v2_metadata_preserves_duplicates_order_and_source(records, reference_draft):
    item = "Unverified operating ownership."
    reference_draft["assumptions"] = [item]
    records["business"]["assumptions"] = [item, "Unverified operating ownership!", item]
    metadata = build_v2(records, reference_draft).metadata_by_source
    assert metadata.lead.assumptions == [item]
    assert metadata.business_analyst.assumptions == [item, "Unverified operating ownership!", item]


def test_v2_retains_seventeen_synthetic_questions_with_source_attribution(records, reference_draft):
    # Independently synthetic data with the same per-source counts as run 03.
    # This does not repair the actual rejected business contribution.
    for source, count, role in (
        (reference_draft, 4, "lead"), (records["business"], 3, "business"),
        (records["risk"], 5, "risk"),
    ):
        source["missing_information"] = [f"Confirm synthetic {role} unknown {i}." for i in range(count)]
    # Retain all invoice-policy confirmations in the synthetic architect fixture.
    records["architect"]["missing_information"].extend([
        "Confirm synthetic discovery ownership.", "Confirm synthetic review participants.",
    ])
    groups = build_v2(records, reference_draft).metadata_by_source.model_dump()
    assert sum(len(group["missing_information"]) for group in groups.values()) == 17
    assert groups["solution_architect"]["missing_information"] == records["architect"]["missing_information"]


@pytest.mark.parametrize("role", ["lead", "business_analyst", "solution_architect", "risk_analyst"])
@pytest.mark.parametrize("field", ["assumptions", "missing_information", "limitations"])
def test_v2_metadata_keeps_per_source_bounds(records, reference_draft, role, field):
    from app.schemas.assessment import AssessmentReportV2
    from pydantic import ValidationError

    report = build_v2(records, reference_draft).model_dump()
    report["metadata_by_source"][role][field] = ["Synthetic overflow."] * 13
    with pytest.raises(ValidationError):
        AssessmentReportV2.model_validate(report)


@pytest.mark.parametrize("mutation", ["missing_source", "extra_source", "flat_metadata", "empty_child_limitations"])
def test_v2_report_rejects_missing_or_ambiguous_metadata(records, reference_draft, mutation):
    from app.schemas.assessment import AssessmentReportV2
    from pydantic import ValidationError

    report = build_v2(records, reference_draft).model_dump()
    groups = report["metadata_by_source"]
    if mutation == "missing_source":
        del groups["business_analyst"]
    elif mutation == "extra_source":
        groups["invented"] = groups["lead"]
    elif mutation == "flat_metadata":
        report["missing_information"] = []
    else:
        groups["business_analyst"]["limitations"] = []
    with pytest.raises(ValidationError):
        AssessmentReportV2.model_validate(report)


@pytest.mark.parametrize("field,limit", [("assumptions", 16), ("missing_information", 16), ("limitations", 12)])
def test_legacy_report_flat_metadata_bounds_remain_unchanged(records, field, limit):
    records["draft"][field] = ["Synthetic historical overflow."] * (limit + 1)
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build(records)


def test_v2_still_requires_tool_source_and_actual_request_matching(records, reference_draft):
    records["request"].desired_outcome = "A different actual desired outcome."
    with pytest.raises(CollaborationRejected, match="^architect_request_mismatch$"):
        build_v2(records, reference_draft)
    records["architect"]["granite_findings"]["invocation_id"] = "22222222-2222-4222-8222-222222222222"
    with pytest.raises(CollaborationRejected, match="^tool_reference_mismatch$"):
        build_v2(records, reference_draft)


def test_v2_still_rejects_missing_architect_invoice_safeguards(records, reference_draft):
    records["architect"]["operational_safeguards"] = []
    with pytest.raises(CollaborationRejected, match="^incomplete_invoice_safeguards$"):
        build_v2(records, reference_draft)


def test_v2_rejects_unexplained_architect_changes_and_accepts_explicit_explanation(records, reference_draft):
    reference_draft["technical_assessment"]["recommended_approach"] = "no_change"
    with pytest.raises(CollaborationRejected, match="^assembled_report_invalid_or_too_large$"):
        build_v2(records, reference_draft)
    reference_draft["technical_assessment"]["architect_disagreements"] = [
        "Synthetic lead recommends retaining the current workflow until discovery is complete."
    ]
    assert build_v2(records, reference_draft).technical_assessment.recommended_approach == "no_change"


def test_v2_rejects_technical_rating_when_technical_information_is_insufficient(records, reference_draft):
    reference_draft["technical_assessment"]["feasibility"] = "insufficient_information"
    reference_draft["technical_assessment"]["architect_disagreements"] = ["Synthetic unresolved technical scope."]
    reference_draft["readiness_inputs"]["technical_feasibility"] = synthetic_rating(50)
    with pytest.raises(CollaborationRejected, match="^insufficient_information_has_technical_score$"):
        build_v2(records, reference_draft)


def test_v2_cannot_accept_numeric_targets(records, reference_draft):
    reference_draft["technical_assessment"]["technical_kpis"] = [{
        "name": "Synthetic metric", "definition": "Collect a baseline first.",
        "target": 95, "alert_threshold": None,
    }]
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_v2(records, reference_draft)


def test_old_v1_output_cannot_be_relabelled_as_v2_to_pass(records):
    raw = collected_json("response")
    raw["schema_version"] = "consulting_draft.v2"
    with pytest.raises(CollaborationRejected, match="^invalid_collaboration_schema$"):
        build_v2(records, raw)


def test_v2_rejection_does_not_expose_untrusted_child_data(records, reference_draft, caplog, capsys):
    records["risk"]["risk_manageability"]["score"] = "SYNTHETIC_PRIVATE_CLIENT_TEXT"
    with pytest.raises(CollaborationRejected) as caught:
        build_v2(records, reference_draft)
    assert str(caught.value) == "invalid_risk_contribution"
    assert caught.value.__suppress_context__
    assert "SYNTHETIC_PRIVATE_CLIENT_TEXT" not in str(caught.value) + caplog.text + str(capsys.readouterr())
