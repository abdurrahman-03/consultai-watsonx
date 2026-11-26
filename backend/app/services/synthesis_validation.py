"""Fail-closed offline checks against independently retained execution evidence."""

import json
import re
from typing import Literal

from pydantic import ValidationError

from app.schemas.architect_synthesis import (
    ArchitectSynthesis, ArchitectSynthesisV2, GraniteFindings, ResolvedReference,
    SynthesisEvidence, ToolReference,
)

Policy = Literal["general", "invoice_reminders"]
INVOICE_SAFEGUARDS = {
    "payment_reconciliation", "duplicate_prevention", "bounded_retries", "failure_handling",
}
# These catch common quantified choices from the observed regressions. They are
# deliberately not described as a semantic verifier or an exhaustive word parser.
QUANTIFIED_CHOICE = re.compile(
    r"\d+(?:[.,]\d+)?\s*(?:[%％]|percent\b|per\s+cent\b|pct\b|weeks?\b|months?\b|years?\b)"
    r"|\b\d{1,2}:\d{2}\b|[$€£]\s*\d",
    re.IGNORECASE,
)


class SynthesisRejected(ValueError):
    """Static error code only; never include model text or evidence in diagnostics."""


def _reject_constant(_value: str):
    raise ValueError("Non-finite JSON number")


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def parse_json_object(content: str, *, max_bytes: int = 100_000) -> dict:
    """Reject fences, duplicate keys, NaN, oversized and non-object JSON."""
    if len(content.encode("utf-8")) > max_bytes:
        raise SynthesisRejected("document_too_large")
    try:
        value = json.loads(content, object_pairs_hook=_unique_object, parse_constant=_reject_constant)
        if not isinstance(value, dict):
            raise ValueError("Expected object")
        return value
    except (ValueError, RecursionError):
        raise SynthesisRejected("invalid_json") from None


def load_evidence(content: str) -> SynthesisEvidence:
    """Accept the repository's provenance wrapper; use only actual input/output."""
    record = parse_json_object(content)
    try:
        return SynthesisEvidence.model_validate({"input": record.get("input"), "output": record.get("output")})
    except ValidationError:
        raise SynthesisRejected("invalid_or_missing_execution_evidence") from None


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)


def _reference_text(reference: ToolReference, evidence: SynthesisEvidence) -> str:
    observed = evidence.output.assessment.get(reference.field)
    if isinstance(observed, str) and reference.index is None:
        return observed
    if isinstance(observed, list) and reference.index is not None and reference.index < len(observed):
        return observed[reference.index]
    raise SynthesisRejected("invalid_tool_reference")


def resolve_source_references(
    result: ArchitectSynthesisV2, evidence: SynthesisEvidence,
) -> list[ResolvedReference]:
    """Read exact text from evidence; do not repair or mutate the agent response."""
    actual = evidence.output
    findings = result.granite_findings
    if (findings.source, findings.model_id, findings.invocation_id) != (
        actual.source, actual.model_id, actual.invocation_id,
    ):
        raise SynthesisRejected("tool_reference_mismatch")
    try:
        return [
            ResolvedReference(field=ref.field, index=ref.index, quote=_reference_text(ref, evidence))
            for ref in findings.references
        ]
    except ValidationError:
        raise SynthesisRejected("invalid_tool_reference") from None


def validate_synthesis(
    content: str, evidence: SynthesisEvidence, *, policy: Policy,
) -> ArchitectSynthesis | ArchitectSynthesisV2:
    """Return accepted structure only; semantic/client-readiness review is separate."""
    if policy not in ("general", "invoice_reminders"):
        raise SynthesisRejected("unknown_validation_policy")
    document = parse_json_object(content, max_bytes=64_000)
    models = {
        "architect_synthesis.v1": ArchitectSynthesis,
        "architect_synthesis.v2": ArchitectSynthesisV2,
    }
    version = document.get("schema_version")
    model = models.get(version) if isinstance(version, str) else None
    if model is None:
        raise SynthesisRejected("invalid_synthesis_schema")
    try:
        result = model.model_validate(document)
    except ValidationError:
        raise SynthesisRejected("invalid_synthesis_schema") from None

    if result.supplied_facts.model_dump(exclude={"verification"}) != evidence.input.model_dump():
        raise SynthesisRejected("supplied_facts_mismatch")

    findings = result.granite_findings
    actual = evidence.output
    if (findings.model_id, findings.invocation_id, findings.source) != (
        actual.model_id, actual.invocation_id, actual.source,
    ):
        raise SynthesisRejected("tool_reference_mismatch")
    for field in ("recommended_approach", "feasibility"):
        if getattr(findings, field) != actual.assessment.get(field):
            raise SynthesisRejected("tool_finding_mismatch")
    if isinstance(findings, GraniteFindings):
        for item in findings.quotes:
            observed = actual.assessment.get(item.field)
            if not (item.quote == observed or isinstance(observed, list) and item.quote in observed):
                raise SynthesisRejected("tool_quote_mismatch")
    else:
        resolve_source_references(result, evidence)

    changed_conclusion = (
        result.recommendation.approach != findings.recommended_approach
        or result.recommendation.feasibility != findings.feasibility
    )
    if changed_conclusion and not result.recommendation.tool_disagreements:
        raise SynthesisRejected("unexplained_tool_disagreement")

    # Supplied text and exact tool quotations may legitimately contain numbers.
    # Only newly authored fields are screened; never silently edit either source.
    authored = result.model_dump(exclude={"supplied_facts", "granite_findings", "schema_version"})
    if any(QUANTIFIED_CHOICE.search(text) for text in _strings(authored)):
        raise SynthesisRejected("unsupported_quantified_choice")

    # This contract defers numeric retry choices. Check this known field
    # separately so a bare count such as "e.g., 3" cannot evade the unit screen.
    # Conservatively reject all numeric literals in retry proposals; semantic
    # review still needs to detect counts written as words.
    if any(
        item.kind == "bounded_retries" and any(char.isnumeric() for char in item.proposal)
        for item in result.operational_safeguards
    ):
        raise SynthesisRejected("unsupported_retry_limit")

    if policy == "invoice_reminders":
        if {item.kind for item in result.operational_safeguards} != INVOICE_SAFEGUARDS:
            raise SynthesisRejected("incomplete_invoice_safeguards")
        # This policy keeps the key ambiguity explicit instead of guessing from
        # loose wording in available_data. These are confirmations, not facts.
        gaps = " ".join(result.missing_information).casefold()
        if not (("due date" in gaps or "payment terms" in gaps) and "timezone" in gaps):
            raise SynthesisRejected("missing_invoice_confirmations")
    return result
