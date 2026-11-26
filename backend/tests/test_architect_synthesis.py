"""Synthetic contract/validator tests; none invoke IBM services."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

import pytest

from app.services.synthesis_validation import (
    SynthesisRejected, load_evidence, parse_json_object, resolve_source_references, validate_synthesis,
)

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = ROOT / "evaluation/fixtures"


@pytest.fixture
def payload():
    return json.loads((FIXTURES / "architect_synthesis_valid.synthetic.json").read_text())


@pytest.fixture
def evidence():
    return load_evidence((FIXTURES / "architect_synthesis_evidence.synthetic.json").read_text())


def validate(payload, evidence, *, policy="invoice_reminders"):
    return validate_synthesis(json.dumps(payload), evidence, policy=policy)


def test_accepts_synthetic_contract_without_mutating_sources(payload, evidence):
    original = deepcopy(payload)
    accepted = validate(payload, evidence)
    assert accepted.recommendation.feasibility == "conditionally_feasible"
    assert accepted.granite_findings.feasibility == "feasible"
    assert payload == original
    assert accepted.model_dump() == original


@pytest.mark.parametrize("field", [
    "supplied_facts", "granite_findings", "recommendation", "proposed_requirements",
    "assumptions", "missing_information", "operational_safeguards", "kpis", "limitations",
])
def test_rejects_missing_sections(payload, evidence, field):
    del payload[field]
    with pytest.raises(SynthesisRejected, match="^invalid_synthesis_schema$"):
        validate(payload, evidence)


@pytest.mark.parametrize("content", [
    "not JSON", '```json\n{}\n```', '{} trailing text', '[]',
    '{"a": 1, "a": 2}', '{"a": NaN}', '{"a": Infinity}',
])
def test_rejects_ambiguous_or_malformed_json(content):
    with pytest.raises(SynthesisRejected, match="^invalid_json$"):
        parse_json_object(content)


def test_rejects_oversized_json():
    with pytest.raises(SynthesisRejected, match="^document_too_large$"):
        parse_json_object('{"text":"' + "x" * 100_000 + '"}')


@pytest.mark.parametrize("field,value", [
    ("invocation_id", "22222222-2222-4222-8222-222222222222"),
    ("model_id", "ibm/granite-other-model"),
])
def test_rejects_wrong_tool_reference(payload, evidence, field, value):
    payload["granite_findings"][field] = value
    with pytest.raises(SynthesisRejected, match="^tool_reference_mismatch$"):
        validate(payload, evidence)


def test_rejects_unsupported_source_attribution(payload, evidence):
    payload["granite_findings"]["quotes"].append({"field": "limitations", "quote": "No multi-currency support"})
    with pytest.raises(SynthesisRejected, match="^tool_quote_mismatch$"):
        validate(payload, evidence)


def test_rejects_joined_source_items_as_a_single_quotation(payload, evidence):
    payload["granite_findings"]["quotes"] = [{
        "field": "data_requirements",
        "quote": "; ".join(evidence.output.assessment["data_requirements"]),
    }]
    with pytest.raises(SynthesisRejected, match="^tool_quote_mismatch$"):
        validate(payload, evidence)


def test_rejects_changed_tool_conclusion(payload, evidence):
    payload["granite_findings"]["feasibility"] = "not_feasible"
    with pytest.raises(SynthesisRejected, match="^tool_finding_mismatch$"):
        validate(payload, evidence)


def test_requires_explanation_when_qualifying_tool_feasibility(payload, evidence):
    payload["recommendation"]["tool_disagreements"] = []
    with pytest.raises(SynthesisRejected, match="^unexplained_tool_disagreement$"):
        validate(payload, evidence)


def test_rejects_invented_client_data(payload, evidence):
    payload["supplied_facts"]["available_data"] = "Validated due dates and production APIs"
    with pytest.raises(SynthesisRejected, match="^supplied_facts_mismatch$"):
        validate(payload, evidence)


@pytest.mark.parametrize("field,value", [("target", 95), ("alert_threshold", "95%")])
def test_rejects_structured_numeric_choices(payload, evidence, field, value):
    payload["kpis"][0][field] = value
    with pytest.raises(SynthesisRejected, match="^invalid_synthesis_schema$"):
        validate(payload, evidence)


@pytest.mark.parametrize("field,value", [
    ("delivery_estimate", "two weeks"), ("pilot_size", 5), ("execution_schedule", "02:00 UTC"),
])
def test_keeps_estimates_and_operational_choices_null(payload, evidence, field, value):
    payload["recommendation"][field] = value
    with pytest.raises(SynthesisRejected, match="^invalid_synthesis_schema$"):
        validate(payload, evidence)


@pytest.mark.parametrize("text", [
    "Alert below 95% success", "Pilot with 5 percent of customers", "Run at 02:00 UTC",
    "Deliver in 2 weeks", "Budget $500", "Pilot with 5 pct of customers",
])
def test_rejects_common_quantified_choices_hidden_in_prose(payload, evidence, text):
    payload["recommendation"]["rationale"] = text
    with pytest.raises(SynthesisRejected, match="^unsupported_quantified_choice$"):
        validate(payload, evidence)


def test_source_numbers_are_preserved_without_becoming_recommendations(payload, evidence):
    record = evidence.model_dump()
    record["input"]["constraints"] = "User mentioned a 95% target, not verified."
    record["output"]["assessment"]["risks"] = ["A 5% failure figure is unverified"]
    evidence = load_evidence(json.dumps(record))
    payload["supplied_facts"]["constraints"] = record["input"]["constraints"]
    payload["granite_findings"]["quotes"].append({"field": "risks", "quote": record["output"]["assessment"]["risks"][0]})
    assert validate(payload, evidence).kpis[0].target is None


@pytest.mark.parametrize("proposal", [
    "Retry a limited number of times (e.g., 3), then escalate.",
    "Retry at most ３ times, then escalate.",
])
def test_rejects_numeric_retry_counts_even_without_percentage_units(payload, evidence, proposal):
    retry = next(item for item in payload["operational_safeguards"] if item["kind"] == "bounded_retries")
    retry["proposal"] = proposal
    with pytest.raises(SynthesisRejected, match="^unsupported_retry_limit$"):
        validate(payload, evidence)


@pytest.mark.parametrize("kind", [
    "payment_reconciliation", "duplicate_prevention", "bounded_retries", "failure_handling",
])
def test_requires_each_invoice_safeguard(payload, evidence, kind):
    payload["operational_safeguards"] = [item for item in payload["operational_safeguards"] if item["kind"] != kind]
    with pytest.raises(SynthesisRejected, match="^incomplete_invoice_safeguards$"):
        validate(payload, evidence)


def test_rejects_duplicate_safeguards_instead_of_counting_them(payload, evidence):
    payload["operational_safeguards"][-1] = deepcopy(payload["operational_safeguards"][0])
    with pytest.raises(SynthesisRejected, match="^invalid_synthesis_schema$"):
        validate(payload, evidence)


@pytest.mark.parametrize("gaps", [
    ["Confirm timezone"], ["Confirm invoice due dates or payment terms"],
])
def test_requires_due_date_and_timezone_confirmations(payload, evidence, gaps):
    payload["missing_information"] = gaps
    with pytest.raises(SynthesisRejected, match="^missing_invoice_confirmations$"):
        validate(payload, evidence)


@pytest.mark.parametrize("change", [
    {"verification": "validated"}, {"description": " "}, {"invented_readiness_score": 95},
])
def test_rejects_verified_labels_blank_requirements_and_extra_fields(payload, evidence, change):
    payload["proposed_requirements"][0].update(change)
    with pytest.raises(SynthesisRejected, match="^invalid_synthesis_schema$"):
        validate(payload, evidence)


@pytest.mark.parametrize("change", [
    {"input": None}, {"output": {"status": "error", "error": {"code": "timeout"}}},
])
def test_rejects_missing_input_or_failed_tool_as_execution_evidence(evidence, change):
    with pytest.raises(SynthesisRejected, match="^invalid_or_missing_execution_evidence$"):
        load_evidence(json.dumps(evidence.model_dump() | change))


def test_policy_is_selected_by_caller_not_model(payload, evidence):
    payload["operational_safeguards"] = []
    assert validate(payload, evidence, policy="general")
    with pytest.raises(SynthesisRejected, match="^incomplete_invoice_safeguards$"):
        validate(payload, evidence, policy="invoice_reminders")


def test_historical_prose_is_rejected_without_rewriting_it(evidence):
    archived = ROOT / "evaluation/results/retail_invoice_draft_regression_01_architect_response.md"
    original = archived.read_bytes()
    with pytest.raises(SynthesisRejected, match="^invalid_json$"):
        validate_synthesis(original.decode(), evidence, policy="invoice_reminders")
    assert archived.read_bytes() == original


def test_supplied_structured_draft_is_rejected_without_rewriting_it():
    response = ROOT / "evaluation/results/retail_invoice_draft_structured_01_response.json"
    source = ROOT / "evaluation/results/retail_invoice_draft_structured_01_tool.json"
    original_response, original_source = response.read_bytes(), source.read_bytes()
    evidence = load_evidence(original_source.decode())
    with pytest.raises(SynthesisRejected, match="^tool_quote_mismatch$"):
        validate_synthesis(original_response.decode(), evidence, policy="invoice_reminders")
    assert response.read_bytes() == original_response
    assert source.read_bytes() == original_source


def test_cli_accepts_synthetic_files_and_redacts_invalid_content(tmp_path):
    command = [sys.executable, str(ROOT / "scripts/validate_architect_synthesis.py"),
               "--evidence", str(FIXTURES / "architect_synthesis_evidence.synthetic.json"),
               "--policy", "invoice_reminders", "--response"]
    valid = subprocess.run(command + [str(FIXTURES / "architect_synthesis_valid.synthetic.json")], capture_output=True, text=True)
    assert valid.returncode == 0
    assert "Human semantic review still required" in valid.stdout
    invalid = tmp_path / "invalid.json"
    invalid.write_text('{"private-test-marker-do-not-echo": "sensitive-test-value"}')
    failed = subprocess.run(command + [str(invalid)], capture_output=True, text=True)
    assert failed.returncode == 1
    assert "invalid_synthesis_schema" in failed.stdout
    assert "private-test-marker" not in failed.stdout + failed.stderr
    assert "sensitive-test-value" not in failed.stdout + failed.stderr
    assert not failed.stderr


def test_generated_prompt_and_schema_are_current():
    check = subprocess.run([sys.executable, str(ROOT / "scripts/sync_architect_contract.py"), "--check"], capture_output=True, text=True)
    assert check.returncode == 0, check.stdout + check.stderr


@pytest.fixture
def v2_payload():
    return json.loads((FIXTURES / "architect_synthesis_v2_valid.synthetic.json").read_text())


def test_v2_resolves_exact_source_text_without_rewriting_response(v2_payload, evidence):
    original = deepcopy(v2_payload)
    accepted = validate(v2_payload, evidence)
    resolved = resolve_source_references(accepted, evidence)
    assert resolved[0].field == "rationale" and resolved[0].index is None
    assert resolved[0].quote == evidence.output.assessment["rationale"]
    assert resolved[1].field == "data_requirements" and resolved[1].index == 0
    assert resolved[1].quote == evidence.output.assessment["data_requirements"][0]
    assert accepted.model_dump() == original
    assert v2_payload == original
    assert "quotes" not in accepted.granite_findings.model_dump()


@pytest.mark.parametrize("reference", [
    {"field": "data_requirements", "index": None},
    {"field": "data_requirements", "index": 99},
    {"field": "rationale", "index": 0},
])
def test_v2_rejects_out_of_range_and_wrong_scalar_list_selectors(v2_payload, evidence, reference):
    v2_payload["granite_findings"]["references"] = [reference]
    with pytest.raises(SynthesisRejected, match="^invalid_tool_reference$"):
        validate(v2_payload, evidence)


@pytest.mark.parametrize("reference", [
    {"field": "data_requirements", "index": -1},
    {"field": "data_requirements", "index": True},
    {"field": "data_requirements", "index": "0"},
    {"field": "secrets", "index": None},
    {"field": "rationale", "index": None, "quote": "invented text"},
])
def test_v2_rejects_invalid_types_fields_and_model_written_quotations(v2_payload, evidence, reference):
    v2_payload["granite_findings"]["references"] = [reference]
    with pytest.raises(SynthesisRejected, match="^invalid_synthesis_schema$"):
        validate(v2_payload, evidence)


def test_v2_rejects_missing_referenced_source_field(v2_payload, evidence):
    record = evidence.model_dump()
    del record["output"]["assessment"]["data_requirements"]
    with pytest.raises(SynthesisRejected, match="^invalid_tool_reference$"):
        validate(v2_payload, load_evidence(json.dumps(record)))


def test_v2_redacts_invalid_source_text(v2_payload, evidence):
    record = evidence.model_dump()
    record["output"]["assessment"]["rationale"] = "private-reference-marker" * 100
    with pytest.raises(SynthesisRejected, match="^invalid_tool_reference$") as rejected:
        validate(v2_payload, load_evidence(json.dumps(record)))
    assert "private-reference-marker" not in str(rejected.value)


def test_v2_does_not_bypass_the_invoice_policy(v2_payload, evidence):
    v2_payload["operational_safeguards"] = []
    with pytest.raises(SynthesisRejected, match="^incomplete_invoice_safeguards$"):
        validate(v2_payload, evidence)


def test_v2_resolution_rejects_different_execution(v2_payload, evidence):
    accepted = validate(v2_payload, evidence)
    record = evidence.model_dump()
    record["output"]["invocation_id"] = "22222222-2222-4222-8222-222222222222"
    with pytest.raises(SynthesisRejected, match="^tool_reference_mismatch$"):
        resolve_source_references(accepted, load_evidence(json.dumps(record)))


def test_v2_does_not_reinterpret_invalid_v1_quotations_as_references(v2_payload, evidence):
    v2_payload["schema_version"] = "architect_synthesis.v1"
    with pytest.raises(SynthesisRejected, match="^invalid_synthesis_schema$"):
        validate(v2_payload, evidence)


def test_latest_supplied_v1_remains_rejected_without_repair():
    response = ROOT / "evaluation/results/retail_invoice_draft_structured_02_response.json"
    source = ROOT / "evaluation/results/retail_invoice_draft_structured_02_tool.json"
    before = response.read_bytes()
    with pytest.raises(SynthesisRejected, match="^tool_quote_mismatch$"):
        validate_synthesis(before.decode(), load_evidence(source.read_text()), policy="invoice_reminders")
    assert response.read_bytes() == before


@pytest.mark.parametrize("field", ["recommended_approach", "feasibility"])
def test_v2_supports_references_to_actual_scalar_conclusion_fields(v2_payload, evidence, field):
    v2_payload["granite_findings"]["references"] = [{"field": field, "index": None}]
    accepted = validate(v2_payload, evidence)
    resolved = resolve_source_references(accepted, evidence)
    assert resolved[0].quote == evidence.output.assessment[field]


@pytest.mark.parametrize("field", ["recommended_approach", "feasibility"])
def test_v2_scalar_conclusions_still_reject_list_indices(v2_payload, evidence, field):
    v2_payload["granite_findings"]["references"] = [{"field": field, "index": 0}]
    with pytest.raises(SynthesisRejected, match="^invalid_tool_reference$"):
        validate(v2_payload, evidence)


def test_supplied_attached_draft_resolves_without_changing_raw_content():
    response = ROOT / "evaluation/results/retail_invoice_runtime_v2_01_response.json"
    source = ROOT / "evaluation/results/retail_invoice_runtime_v2_01_tool.json"
    before = response.read_bytes()
    evidence = load_evidence(source.read_text())
    result = validate_synthesis(before.decode(), evidence, policy="invoice_reminders")
    resolved = resolve_source_references(result, evidence)
    assert [item.quote for item in resolved[:2]] == ["deterministic_automation", "feasible"]
    assert all(kpi.target is None for kpi in result.kpis)
    assert response.read_bytes() == before
