# Architect synthesis contract — local milestone

The current architect prompt requests `architect_synthesis.v2` JSON. The offline
validator also retains v1 support to audit earlier responses without changing them.

Latest status: the supplied live execution now passes full offline validation;
see `evaluation/results/retail_invoice_live_v2_01_review.json`. Cross-service
integration is complete on that user-provided live evidence. No independent
runtime replay or deployment-version trace was collected. Source/quality caveats
are retained; client-ready report acceptance and broader evaluation remain open.

The first supplied real v2 draft now **passes** the offline validator and source
resolution: `evaluation/results/retail_invoice_draft_v2_01_review.json`. This is
user-evidenced draft integration, not live-runtime verification or client-report
acceptance. Its manual review retains a reminder-timing wording caveat and the
need to confirm provider-event measurement semantics. No raw result was repaired.
This is preparation for a validated agent response, not the final multi-agent
consulting report or proof of improved model behavior. Nothing in this milestone
imports an agent, runs inference, loads credentials or changes hosted tool code.

## What changed and why

The previous free-text response incorporated Granite's output but added unsupported
targets and described unverified requirements as validated. Validating only the
tool response cannot constrain a later agent response. We now validate the final
response separately against retained execution evidence.

The Pydantic source is `backend/app/schemas/architect_synthesis.py`
(`ArchitectSynthesisV2` is the current model).
`scripts/sync_architect_contract.py` generates both
`orchestrate/contracts/architect_synthesis.schema.json` and the schema block inside
the existing architect YAML. Its identity, native model and tool binding stay
unchanged. This uses the existing native agent's instructions; no new runtime
configuration fields or server-enforced structured decoding are assumed.

| Section | Meaning and checks |
| --- | --- |
| `supplied_facts` | Exact copy of retained tool input, labelled `user_supplied_unverified`; no invented data availability |
| `granite_findings` | Matching source/model/ASCII invocation ID and original approach/feasibility; v2 uses validated field/index references, resolved to exact source text by Python |
| `recommendation` | Architect's own assessment; feasible recommendations remain conditional; changes to Granite's conclusion require an explanation |
| `proposed_requirements` | Proposed fields/capabilities labelled `proposed_unverified` |
| `assumptions`, `missing_information` | Explicit assumptions and unanswered questions; missing information cannot be an empty list in this version |
| `operational_safeguards` | Concrete, unverified proposals; duplicate safeguard kinds rejected |
| `kpis` | Candidate names/definitions; `target` and `alert_threshold` must be explicit `null` |
| `limitations` | Nonempty advisory limitations, subject to semantic review |

All fields are required. Extra properties, wrong types, blank required text,
Markdown fences, trailing commentary, duplicate JSON keys, non-finite numbers
and oversized documents are rejected. No accepted content is trimmed, repaired,
supplemented or substituted. A tool-error JSON response is not a successful
synthesis and cannot pass the success validator.

The contract defers **all** numeric operational choices: `delivery_estimate`,
`pilot_size`, `execution_schedule`, KPI `target` and `alert_threshold` must be
`null`. Even numbers supplied by a user stay in `supplied_facts` rather than
becoming accepted targets. Supporting grounded numeric recommendations is a
future contract extension. The existing seven-day client rule is preserved in
the source facts; this restriction does not remove source numbers.

## Why v2 uses references

Two supplied structured drafts repeatedly joined source lists into quote strings,
despite exact-copy instructions. The second still fails v1 validation on one
`data_requirements` quote. Rather than relying on more transcription prompts,
v2 removes model-written quotations. A finding contains `references`, for example:

```json
[
  {"field": "rationale", "index": null},
  {"field": "data_requirements", "index": 0}
]
```

Null selects a scalar string; a zero-based index selects one list item. The
backend checks that each field exists, the index matches scalar/list type and
is in range, and source metadata matches the retained execution. Negative,
boolean or string indices and additional model-written `quote` properties are
rejected. `resolve_source_references()` returns separate `ResolvedReference`
objects whose text comes directly from the evidence. It does not add text to
the raw response or create a repaired execution artifact. These are derived
citations, suitable for a later renderer, not new model findings.

The current synthetic v2 fixture demonstrates resolution and preserves its input
unchanged. v1 uses its original exact-quotation rule; joining source list items
still fails. No collected v1 record is converted to v2 to claim a successful run.
Human review must check that selected references cover relevant caveats; valid
references alone do not establish completeness or a correct recommendation.

The reference vocabulary includes all assessment fields, including the scalar
`recommended_approach` and `feasibility`. An additional user-supplied draft exposed
their omission from the original v2 allowlist; this is corrected without changing
the attached response or relaxing exact source matching. Legacy v1 quotation
fields remain unchanged. See `evaluation/results/retail_invoice_runtime_v2_01_review.json`.

## How source matching works

`backend/app/services/synthesis_validation.py` requires a separate evidence file
containing actual `input` and successful `output`, like the first retained tool
record. Provenance/review wrapper fields are permitted and ignored for matching.
The minimal evidence envelope validates metadata and typed assessment values;
it does not replace the hosted tool's full assessment schema or semantic review.

The response cannot establish its own reference ID or support findings using
its own text. The validator checks references (or legacy v1 quotes) against that
external record. It compares supplied facts with the **actual retained tool arguments**,
not the agent's narration. Comparing the arguments with the original business
request is still necessary: the model could already have altered facts before
calling the tool. File comparison is not authentication of an IBM trace, proof
of a live environment, or verification of the client's systems.

The second historical tool record has `input: null` because the actual arguments
were not supplied. It deliberately cannot pass this complete evidence check.
Do not reconstruct missing arguments from the final reply or reformat historical
prose into an allegedly collected structured result.

The caller must select `--policy`; the model cannot choose it. `invoice_reminders`
requires proposals for payment reconciliation, duplicate prevention, bounded
retries and failure handling, plus due-date/payment-term and timezone confirmation
in missing information. The last check conservatively looks for the literal
phrases `due date` or `payment terms`, and `timezone`; the prompt specifies these
terms. General policy does not enforce invoice-specific safeguards. A future API
must select its policy from trusted application configuration.

## Run locally

From the repository root:

```sh
source scripts/activate.sh
python scripts/sync_architect_contract.py --check
python -m pytest
python scripts/validate_architect_synthesis.py \
  --response evaluation/fixtures/architect_synthesis_v2_valid.synthetic.json \
  --evidence evaluation/fixtures/architect_synthesis_evidence.synthetic.json \
  --policy invoice_reminders
```

The fixture pair is entirely **synthetic**. The fixed UUID and zero latency do
not represent a service execution. Successful validation prints only a summary
and exits zero. Failure prints a static code and exits one, without client/model
content, credentials or raw Pydantic diagnostics. Neither command loads `.env`.

After changing the Pydantic contract, regenerate and inspect the local files:

```sh
python scripts/sync_architect_contract.py
python scripts/sync_architect_contract.py --check
```

No Python/frontend dependencies changed; the existing manifests and locks remain
applicable. The hosted tool and secure connection need no reimport for this change.

## What a pass does and does not establish

A pass establishes structure, supplied-fact/reference matching (quotation matching
for v1) and the
selected deterministic checks. It is **not client acceptance**. The common numeric
choice screen catches digit-based percentages, percentage words following digits,
clock times, currency amounts and some duration units in architect-authored prose.
It excludes exact source facts and quotations so evidence is preserved. It is not
an exhaustive quantity parser: written-out targets, unsupported plain counts,
paraphrased estimates, or different notation can escape it.

The first supplied structured draft exposed a bare retry count (`e.g., 3`) that
the generic screen did not cover. A targeted check now conservatively rejects
all numeric literals in `bounded_retries` proposals, including Unicode digits.
That field must describe a bounded policy with limits pending confirmation;
counts written as words still require semantic review. This does not block a
source-supplied reminder delay appearing in other fields.

That draft also joined entire source lists into strings. Such joins remain
invalid v1 quotes even when their wording is faithful. A later v1 draft fixed
due-date confirmation and numeric retry choices but still joined one quote;
this motivated v2 references above. The archived responses are unchanged and
still rejected; no corrected response is passed off as a real execution.
See `evaluation/results/retail_invoice_draft_structured_02_review.json`.

Human review must still check whether:

- Conditions actually qualify feasibility and expose unresolved data/policy gaps.
- Due date is distinguished from invoice creation date; a simple overdue flag
  does not establish how long the invoice is overdue.
- Safeguard descriptions genuinely address reconciliation before sending,
  idempotency, bounded retries and escalation, rather than just having the labels.
- No prose claims data validation, low risk, compliance, inbox delivery or
  production readiness without evidence.
- Quantities are not hidden in words, and selected source references do not omit
  critical caveats. Valid references do not prove completeness.

There is no automatic refusal/retry or API gate in the hosted agent yet. This
offline validator becomes a reusable acceptance boundary for a future backend;
until then it must be run explicitly on saved responses. The native agent can
still violate prompt instructions or produce truncated JSON; rejection is the
expected behavior in that case, without automatic re-execution.

## Live verification workflow (now user-evidenced; retained for reproduction)

The successful supplied v2 draft is retained separately from synthetic fixtures
and earlier rejected v1 responses. Do not repeat it merely for reconfirmation.
Configure live credentials privately and check actual account region/project/model
access, permissions and allowance. Follow section 6 of the
[integration guide](watsonx_tool_integration.md#6-deploy-and-verify-the-live-version)
for deployment and one authorized live test with clarified reminder timing.
Save actual tool arguments/output and final JSON in new files, validate them and
review semantics. A successful draft or deployment alone is not live execution
evidence; preserve the observed version/environment information too.

The successful live result is now retained separately under
`evaluation/results/retail_invoice_live_v2_01_*`. Do not rerun it merely for
reconfirmation. Next implement the offline readiness scoring rubric/contract and
then native specialist collaboration, following [the roadmap](roadmap.md).

Implementation references: [Pydantic strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/)
and [custom validators](https://docs.pydantic.dev/latest/concepts/validators/).
Behavior is also tested against the installed, locked Pydantic version.
