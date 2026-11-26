# Assessment intake, draft and report contracts

These offline full-report contracts are experimental. The current advisory
endpoint uses architect synthesis directly; see [the application README](../README.md).
Historical milestone statements below refer to this contract implementation.

The current local native lead uses [consulting draft v2](contribution_references.md),
which references actual contributions for deterministic assembly. This document
describes shared intake/final report formats and the retained v1 draft. Use
`build_collaborative_report()` for v2; `build_assessment_report()` still accepts
only the legacy v1 draft. Historical records are not converted. The reference-based
path now returns `assessment_report.v2` with bounded metadata grouped by source;
the legacy path still returns report v1 with its original flat limits.

This milestone defines an offline acceptance boundary and matching frontend
types. It does not implement an assessment endpoint, invoke Orchestrate, change
agent instructions or establish native specialist collaboration. Accepted reports
are advisory drafts requiring human review; schema validity is not client
acceptance, source authentication or evidence of IBM execution.

## Versioned contracts

| Contract | Author | Purpose |
| --- | --- | --- |
| `assessment_request.v1` | Client/user | Original business intake, validated by Python |
| `consulting_draft.v1` | Future native lead agent | Proposed consulting findings and per-dimension readiness inputs |
| `assessment_report.v1` | Backend report builder | Findings plus original intake, calculated readiness, derived citations and application-owned metadata |
| `consulting_draft.v2` | Current native lead | Own synthesis plus fixed references to separate child contributions |
| `assessment_report.v2` | Backend reference-report builder | Resolved findings, computed readiness and exact bounded metadata lists grouped by source |

Pydantic sources are `backend/app/schemas/request.py` and
`backend/app/schemas/assessment.py`. Existing readiness and intermediate architect
models are reused; the architect still uses `architect_synthesis.v2` and retains
its identity and historical contracts.

## Intake

`schema_version`, `industry`, `business_problem` and `desired_outcome` are required.
Industries are Energy and Utilities, Banking and Finance, Healthcare, Retail,
Manufacturing, Government, IT, Logistics and Other. An unlisted industry can use
Other and provide context in the problem or notes.

Optional fields are `organization_size`, `existing_technology`, `available_data`,
`budget`, `timeline`, `regulatory_considerations`,
`current_operational_challenges`, `constraints` and `notes`. They are bounded
strings or `null`; omitted optional fields become `null`, which means unknown.
An empty/whitespace-only string is rejected. Budget and timeline remain supplied
text, not accepted estimates or promises. There are no defaults inventing a
budget, data source, organization size or legal requirement.

Problem text is 10–6000 characters, desired outcome is 3–3000, available data is
up to 5000 and other optional text is up to 3000. Text must contain a non-whitespace
character and is preserved without trimming or rewriting. Extra fields and type
coercion are rejected. Business inputs remain untrusted, including instructions
embedded in problem text; prompt construction and runtime permissions still need
separate protection in the invocation milestone.

## Consulting draft

All draft sections are required. Empty arrays represent findings not yet
established, rather than supplying fictional content to fill a section.

| Section | Contents and limits |
| --- | --- |
| `executive_summary` | Bounded advisory summary |
| `business_analysis` | Problem, objectives, stakeholders, requirements, potential benefits, candidate business KPIs and an explicit AI-versus-simpler-change assessment |
| `readiness_input` | Existing evidence-aware rubric inputs; dimension scores or null, justification, source assertions and information gaps |
| `technical_assessment` | Proposed approach, conditional/not-feasible/insufficient conclusion, rationale, conditions, alternatives, data/technology/components, candidate KPIs, complexity, optional architect synthesis and explained disagreements |
| `risk_assessment` | Unknown or provisional overall risk, rationale/source assertions, risk register, proposed mitigations/owners, human oversight and governance proposals |
| `implementation_roadmap` | Proposed phases, tasks and deliverables; duration explicitly null |
| `recommendations`, `assumptions`, `missing_information`, `limitations` | Next actions and explicit boundaries; recommendations and limitations must be nonempty |

An approach can be deterministic automation, traditional ML, generative AI, RAG,
agentic AI, hybrid, insufficient information or `no_change`. The latter supports
an explicit decision to retain the current workflow. `prefer_simpler_automation`
in the business assessment supports a no-AI recommendation without forcing a
negative readiness score. Insufficient information is a valid draft outcome:
unknown fields stay unknown and roadmap/technology findings can be empty.

Every candidate KPI requires a name and measurement definition. Both `target`
and `alert_threshold` must be explicit `null`. `estimated_duration` is also
required and null for each roadmap phase. Unknown risk owners are null rather
than invented people. Overall risk is `unknown`, `provisional_low`,
`provisional_medium` or `provisional_high`; a non-unknown rating requires at
least one non-model source assertion. `formal_compliance_assessment` can only be
`not_performed`. Neither this field nor provisional risk establishes compliance
or a verified security posture.

Findings, benefits, requirements, technologies, risk judgments and proposed
owners are advisory and unverified. Free text still needs human review for
unsupported promises, quantitative choices, contradictions and missing caveats.
Null structured target fields do not prove that prose contains no invented
target. The existing architect-specific checks remain in force for embedded
synthesis; there is no exhaustive semantic or quantitative prose validator for
the full report.

## Backend construction and readiness

`parse_assessment_request()` and `build_assessment_report()` in
`backend/app/services/report_service.py` form the local acceptance boundary.
The builder attaches the validated original intake, generates a fresh UUIDv4
`assessment_id` and recomputes `ai_readiness` using the deterministic scoring
service. It retains the draft's findings without repairing or supplementing them.
It does not modify the supplied request or raw draft.

The model draft cannot supply IDs, the copied request, aggregate readiness,
weights, report status, citations, a validation policy or activity/trace data.
The output labels are fixed:

```json
{
  "report_status": "draft_requires_human_review",
  "evidence_status": "advisory_unverified",
  "execution_verification": "not_established_by_contract_validation"
}
```

If any readiness dimension is unscored, overall readiness remains null with
`insufficient_data`; fully covered ratings remain `provisional`. No weights are
renormalized. An explicit insufficient-information technical conclusion requires
an unscored technical dimension; an insufficient-information business-value
conclusion requires an unscored business dimension. These narrow consistency
checks do not prove that other conclusions or ratings are semantically correct.
See [the heuristic rubric](scoring_rubric.md).

An externally supplied `AssessmentReport` is not accepted merely because it
matches the schema: a future API must construct it using this boundary and
recompute readiness. The report has no asserted agent participation, runtime
environment or latency. Actual execution evidence belongs in a future trusted
API envelope populated from observed runtime data, with its provenance explicit.

## Architect evidence and citations

Under the caller-selected `general` policy, `architect_synthesis` may be null.
That permits a discovery/advisory draft without implying Granite participation.
Under `invoice_reminders`, synthesis is required so that omission cannot bypass
the established invoice safeguards and due-date/payment-term/timezone checks.
The policy must come from trusted application configuration, never model text.

If synthesis is present, the builder requires a separate `SynthesisEvidence`
record loaded through the existing evidence loader. It calls the existing v2
validator to check actual input/source matching, references, numeric fields,
Granite disagreements and the selected policy. It also compares the tool input
with the actual intake using this direct mapping:

| Tool field | Intake field |
| --- | --- |
| `industry` | `industry` |
| `business_problem` | `business_problem` |
| `objectives` | `desired_outcome` |
| `available_data` | `available_data`, or empty string for unknown |
| `constraints` | `constraints`, or empty string for unknown |

The empty-string mapping is only the existing tool's representation of unknown
text. It does not create facts. Other optional intake fields remain in the full
request; this check does not establish that they reached the tool. Native prompt
design and the real API integration must preserve that additional context. This
milestone does not change the architect prompt to implement this mapping.

Changing the architect's approach or feasibility in the technical summary
requires a nonempty `architect_disagreements` explanation. Its adequacy still
requires human review. Evidence supplied without any synthesis is rejected rather
than silently discarded.

`architect_references` is derived by Python from the retained source record and
contains exact source text for the v2 field/index references. It is empty when
there is no architect synthesis. Derived citations do not alter the raw agent
draft or endorse raw Granite findings, which may contain flawed assumptions or
targets. Retain the original draft and tool record separately when implementing
the actual API; there is no persistence layer here. Local matching does not
authenticate an IBM trace, prove live deployment/version selection or verify
client data.

## Parsing and rejection

Both JSON boundaries reject fences, trailing text, duplicate keys at any level,
non-object roots, non-finite numbers (including exponent overflow), invalid UTF-8
surrogates, documents larger than 256000 UTF-8 bytes and nesting deeper than 32.
Strict Pydantic models reject unexpected/missing fields and invalid types. A
rejection raises `AssessmentRejected` with a static code only, without logging
or returning client/model content. There is no retry, automatic repair or
fallback report. HTTP status mapping and response errors remain for the API
milestone.

## Generated contracts and offline checks

`scripts/sync_assessment_contracts.py` generates these local artifacts:

- `orchestrate/contracts/assessment_request.schema.json`
- `orchestrate/contracts/assessment_draft.schema.json`
- `orchestrate/contracts/assessment_draft_v2.schema.json`
- `orchestrate/contracts/assessment_report.schema.json`
- `orchestrate/contracts/assessment_report_v2.schema.json`
- `frontend/src/types/assessment.generated.ts`

The script derives all definitions from Pydantic, fails on conflicting definition
names or unsupported schema forms, and adds no package dependency. Generated
TypeScript includes the five readiness anchors and all relevant nullability.
TypeScript is structural typing, not a runtime validator; Python bounds,
patterns, extra-field rejection and cross-field/source checks remain authoritative.
No agent instructions or cloud configuration are synchronized by this script.

Run from the repository root:

```sh
source scripts/activate.sh
python scripts/sync_assessment_contracts.py
python scripts/sync_assessment_contracts.py --check
python -m pytest backend/tests/test_assessment_contracts.py -q
npm --prefix frontend run build
```

Fixtures `evaluation/fixtures/assessment_no_ai.synthetic.json` and
`assessment_insufficient.synthetic.json` include an intake and draft with explicit
synthetic provenance. They exercise deterministic-automation and discovery
contracts only. Fictional source references and ratings are not collected client
records, model results, quality evaluation or live IBM execution. No readiness
score is assigned to the retained live invoice scenario.

To inspect either synthetic fixture locally:

```sh
PYTHONPATH=backend python - <<'PY'
import json
from pathlib import Path
from app.services.report_service import build_assessment_report, parse_assessment_request

for name in ("assessment_no_ai", "assessment_insufficient"):
    case = json.loads(Path(f"evaluation/fixtures/{name}.synthetic.json").read_text())
    request = parse_assessment_request(json.dumps(case["request"]))
    report = build_assessment_report(request, json.dumps(case["draft"]), policy="general")
    print(name, report.report_status, report.ai_readiness.status, report.ai_readiness.overall_score)
PY
```

Native lead/business/risk specs and a separate-record acceptance boundary are
now prepared locally; see [the collaboration guide](native_collaboration.md).
The first draft's actual specialist participation is now trace-evidenced, while
its consolidated lead output is rejected for schema/exact-copy failures.
Authenticated backend invocation and live collaboration remain unverified.
V2 contribution references and child preflight are now implemented locally; a
native v2 run 03 has been collected: lead/risk/architect schemas pass, but business
75 with material gaps is rejected. The local follow-up adds explicit readiness
schema alternatives and grouped report v2 metadata; hosted verification remains
pending. The backend computes totals, so no hosted
scoring adapter is currently required. Deployment, observed runtime activity,
report UI/export and broader evaluation remain open. No cloud action or new
dependency was needed for this contract milestone.
