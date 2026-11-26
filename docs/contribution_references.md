# Consulting draft v2 — validated contribution references

Implemented locally on 2026-11-26. This milestone removes model transcription of
specialist sections/readiness objects. It does not authenticate an arbitrary
bundle, establish client readiness or prove that hosted agents follow the new
prompt. Native v2 execution is now collected in run 03: the lead/risk/architect
schemas validate, but invalid business readiness stops report assembly. Existing v1 failures and
their review artifacts remain unchanged and rejected.

## Why the handoff changed

In two authenticated draft runs, the lead changed specialist readiness objects
despite exact-copy instructions. Run 01 also inserted business contribution
metadata in the wrong section. Run 02 removed that metadata defect but introduced
a risk score of 25 alongside six material gaps. Repeating these objects through
the lead creates an unnecessary transcription step; an invalid child still needs
to fail validation regardless of how faithfully the lead copies it.

The current lead prompt requests `consulting_draft.v2`. Python validates the
actual child records first and resolves fixed references to their fields. This
is deliberate composition of a new protocol, not automatic repair of a v1 draft.
The native lead remains responsible for actual delegation, cross-specialist
reasoning and its own synthesis; no Python agent loop replaces Orchestrate.

Latest actual run: `evaluation/results/retail_invoice_collaboration_03_review.json`.
The first observed v2 lead returns valid references and no copied child sections.
Risk keeps its rating null, but business assigns 75 with three material gaps,
correctly rejected as `invalid_business_contribution`. Separate metadata counts
showed 17 unique questions exceeded the then-current flat cap of 16; no source
question was discarded and no report was constructed. The local follow-up now
publishes gap-first readiness rules in JSON Schema, strengthens the business
prompt and introduces grouped report v2 metadata. Hosted verification of these
changes remains pending. This is narrower evidence
than full native report acceptance.

## Lead contract

`AssessmentDraftV2` is defined in `backend/app/schemas/collaboration.py`. It has
the following required reference object:

```json
{
  "contribution_references": {
    "business": "business_analyst:business_analysis.v1",
    "architect": "Untitled_Agent_1_8781x2:architect_synthesis.v2",
    "risk": "risk_analyst:risk_analysis.v1"
  }
}
```

These three constants select exactly one required role/version from the separate
bundle supplied by application code. They are not runtime agent/trace IDs and
do not constitute proof of a call. Wrong roles, versions, missing references,
additional selectors and copied source objects are rejected.

The rest of the lead's draft contains:

- Its executive summary and technical summary, including an explanation of any
  changed architect approach/feasibility.
- `readiness_inputs` with only `data_readiness` and `technical_feasibility`.
- Proposed roadmap, recommendations and its own cross-specialist assumptions,
  missing information and limitations.

There is no copied `business_analysis`, `risk_assessment`, embedded architect,
business/organizational/risk dimension, v1 `readiness_input`, aggregate score,
application ID or execution metadata. `TechnicalSummary` excludes the architect
object; the final report's existing `TechnicalAssessment` includes it after
resolution. Null targets, thresholds and duration fields still apply.

The lead's metadata lists may be empty when it has no additional findings;
required child limitations are retained during assembly. Each child group still
requires at least one limitation; the lead group may be empty.

## Deterministic assembly

`build_collaborative_report()` dispatches by the supplied draft version. V1 keeps
its original exact-copy validation. For v2 it follows this sequence:

1. Require separate business, architect and risk records and actual tool evidence.
2. Validate business/risk schemas and readiness invariants, then validate the
   architect against its retained tool record and the caller-selected policy.
3. Validate the v2 lead document and its fixed selectors.
4. Resolve the fields below directly from the validated source objects.
5. Retain bounded metadata by source, recompute readiness and apply
   original intake/tool matching and report consistency rules.

| Report field | Actual source |
| --- | --- |
| `business_analysis` | Business child's `business_analysis` |
| `risk_assessment` | Risk child's `risk_assessment` |
| `technical_assessment.architect_synthesis` | Entire validated architect v2 response |
| Readiness business value | Business child's `business_value` |
| Readiness organizational readiness | Business child's `organizational_readiness` |
| Readiness risk manageability | Risk child's `risk_manageability` |
| Readiness data/technical dimensions | Lead's two validated `readiness_inputs` |

The output is now explicitly `assessment_report.v2`. It has `metadata_by_source`
with exactly four required groups: `lead`, `business_analyst`, `solution_architect`
and `risk_analyst`. Each contains `assumptions`, `missing_information` and
`limitations`, each capped at 12 entries, matching source contribution bounds.
Child limitations remain nonempty. The architect group refers to the preserved
internal agent `Untitled_Agent_1_8781x2`; its label is not runtime authentication.
The report has no flat root metadata lists. Across four groups each category is
bounded at 48 entries. Exact strings, order and duplicates are retained within
each source, with no truncation, paraphrasing or cross-source deduplication.
Dimension-level questions remain intact inside readiness objects as well.

Historical `assessment_report.v1` and `consulting_draft.v1` retain their flat limits:
16 assumptions, 16 information gaps and 12 limitations. They are not upgraded or
relaxed. The explicit new format avoids rejecting individually valid source
contributions merely because their combined questions exceed a legacy flat cap.
Invalid or oversized individual contributions still fail preflight. The static
`assembled_report_invalid_or_too_large` code remains for invalid composed findings,
including unexplained architect changes.

`assemble_reference_report()` and the legacy builder in `report_service.py` share
the same source-policy, request-matching and readiness checks. No synthetic v1 model
response is created as an intermediate. The raw v2 message and raw child records
stay separate from the derived report. No input object is mutated and no failed
record is relabelled as successful execution evidence.

## Invalid contributions stay invalid

V2 preflight reports `invalid_business_contribution` or
`invalid_risk_contribution` using static codes without private payload content.
A score of 25 with material questions is rejected before report construction;
Python does not assume the model meant null, remove its questions or renormalize
weights. The actual run-02 risk and run-03 business records are covered by
regressions asserting rejection. Missing records, mismatched tool sources/intake, omitted invoice
safeguards, invented targets and unsupported architect versions still fail.

The lead prompt asks for the existing `consulting_failure.v1` alternative if it
observes a bad/missing contribution. That remains best-effort model behavior.
The guaranteed machine check is the backend acceptance boundary before report
assembly. There is no hosted validator tool, automatic retry or inference repair.
Business and risk prompts order their decisions explicitly: identify material gaps
first; any such gaps require null, rather than a weak numeric anchor. Generated
DimensionAssessment schemas expose the same two alternatives: null with a gap,
or an anchored integer with empty gaps and at least one non-model evidence entry.
This does not enforce hosted decoding or prove that evidence warrants an anchor.

Role selectors and schema validation cannot authenticate the bundle's source,
match business/risk findings semantically to a client, verify controls or detect
every incorrect source-kind label. The caller must supply the actual same-run
records, reject ambiguous multiple child results and preserve authenticated trace
provenance separately. Generated proposals are still model output, not inspected
client evidence. Human review remains necessary. The readiness rubric remains a
heuristic decision-support tool, not a scientifically validated assessment.

Report labels remain `draft_requires_human_review`, `advisory_unverified` and
`not_established_by_contract_validation`; successful composition does not upgrade
runtime verification or formal compliance status.

## Sources and generated files

- `backend/app/schemas/collaboration.py`: v2 lead model and fixed references.
- `backend/app/services/collaboration_validation.py`: version dispatch, child
  preflight, source metadata grouping and resolution.
- `backend/app/services/report_service.py`: common final report assembly/scoring.
- `orchestrate/agents/lead_consultant.yaml`: current native v2 lead prompt.
- `orchestrate/agents/risk_analyst.yaml`: explicit gap-first rating instruction.
- `orchestrate/contracts/assessment_draft_v2.schema.json`: generated v2 schema.
- `orchestrate/contracts/assessment_report_v2.schema.json`: grouped output schema.
- `orchestrate/contracts/lead_response.schema.json`: current v2/failure alternatives.
- `frontend/src/types/assessment.generated.ts`: generated v1 and v2 types.

`sync_assessment_contracts.py` retains the v1 draft schema and generates v2 beside
it. `sync_collaboration_contracts.py` updates only the lead/business/risk generated
schema/rubric blocks. Neither imports agents. Existing architect YAML and baseline,
dependencies and locks remain unchanged. Pre-change lead/risk local snapshots
are retained as `agents/baselines/*.pre_reference_v2.yaml`; these are not remote
exports or deployment-version evidence. Snapshots before the grouped-report
change are retained as `agents/baselines/*.pre_report_v2.yaml`.

## Verify locally

From the repository root:

```sh
source scripts/activate.sh
python -m pytest
python scripts/sync_assessment_contracts.py --check
python scripts/sync_collaboration_contracts.py --check
python scripts/sync_architect_contract.py --check
orchestrate/.venv/bin/python scripts/validate_collaboration_agents.py
orchestrate/.venv/bin/python -m unittest discover -s orchestrate/tests -v
npm --prefix frontend run build
```

After editing the Pydantic contract:

```sh
python scripts/sync_assessment_contracts.py
python scripts/sync_collaboration_contracts.py
```

`evaluation/fixtures/consulting_draft_v2.synthetic.json` is an entirely synthetic
lead example, not a new agent response. Tests pair it with synthetic child/tool
records for valid no-AI/discovery assembly and weighted arithmetic. A synthetic
62.5 arithmetic result is not a client readiness score. Both collected v1 lead
responses remain rejected under their original rules, and the original invalid
run-02 risk output is rejected by v2 preflight too.

## Runtime verification workflow after local fixes

Run 03 already exercised draft v2. The local gap-first/schema and grouped-report
changes pass offline checks; a new hosted regression remains pending.

Reconcile any remote edits, then import **business, risk and lead** from the current
local YAMLs. All three contain updated generated readiness schema blocks; business
and lead also have instruction changes. Preserve the architect without reimport.
The lead produces consulting_draft.v2, so capture its actual v2
message rather than changing an older response's version string. After actual
target/model/permissions/connection/allowance checks and authorization for a
chargeable run, perform one fresh Preview test. Retrieve that existing trace and
all child/tool records through the supported read-only interface.

Use the same `build_collaborative_report()` signature shown in
[the collaboration guide](native_collaboration.md). It now accepts v2 and resolves
references, but only when each actual child is valid. A failed risk response
requires diagnosis, not a reconstructed passing report. Live publishing,
backend invocation and broad quality evaluation remain separate milestones.
