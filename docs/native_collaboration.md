# Native specialist collaboration — local preparation

Status reviewed 2026-11-26: all three specialists participated in two draft runs,
independently evidenced by authenticated runtime traces. The newer run contains
the lead/risk clarification markers and fixes the earlier extra business fields,
but is **rejected** for a numeric risk rating with unresolved material gaps and
changed readiness objects. The local lead now requests `consulting_draft.v2`
contribution references, with Python child preflight and deterministic assembly;
see [the v2 contract](contribution_references.md). Its first native Preview lead
schema now passes, while business readiness preflight rejects 75 with material
gaps and a diagnostic exposed 17 merged questions above the legacy cap of 16.
The local follow-up now retains questions by source in assessment_report.v2 and
publishes gap-first readiness rules in the generated schemas. Updated business,
risk and lead prompts await import and runtime verification.
See `evaluation/results/retail_invoice_collaboration_03_review.json`.
All four local specs validate against ADK **2.20.0**.
The earlier architect-to-Granite live gate remains accepted on its retained user
evidence; these newer traces are draft evidence only and involved no replay.

## Latest collection without manual payload copying

`evaluation/results/retail_invoice_collaboration_02_review.json` records the
Preview run at 00:09 Dubai time on 2026-11-26. Trace
`2f281f460f84a801a1b07638f79464fe` was selected as the latest lead trace and its
83 observations were retrieved through the authenticated read-only API. The
actual intake, child outputs, final message text, tool record and selected
provenance are retained. No accepted report was generated and no inference ran
during collection.

Business and architect validation pass; the risk child and lead fail because
risk manageability is 25 with six unresolved material gaps. Readiness objects are
still rewritten, even though the main business/risk/architect sections now match
their children exactly. Prior prompt clarification markers are present in the
runtime system inputs, so repeating those same prompt-only instructions has not
established reliable consolidation. Current work should move toward validated
contribution references and deterministic assembly, retaining these rejected v1
records unchanged and enforcing invalid-child failure. That local implementation
has now been exercised in run 03: the lead v2 schema passes, but business readiness
and the then-current report metadata capacity blocked acceptance. Local fixes
are now tested offline; a new authorized regression remains pending.

For future collection requests, provide the agent, Preview/live context and
approximate run time or trace/session ID. With valid ADK authentication, existing
trace records can be retrieved and checked without copying payloads or rerunning
inference. The reusable collector CLI is not yet packaged; this capability has
been exercised through the installed ADK Python client.

## First draft result and read-only trace recovery

The retained review is
`evaluation/results/retail_invoice_collaboration_01_review.json`. The raw lead
attachment is unchanged; three actual child outputs, original request, tool
record and selected trace data are saved separately. The UI exposed transfer
acknowledgments only, so the missing responses were recovered from the existing
trace rather than reconstructed from the lead's final report.

Trace `a653ba2c2c5b66d641ecf943d1fd533b` contains 83 observations with no next
cursor. It reports draft execution, the three child workflow identities/IDs,
parent relationships, the actual tool result and a final lead object matching
the attachment. Metadata on some child spans inherits the lead's `agent.name`;
actor attribution uses the child workflow's `current_agent`/`current_agent_id`
and its collaborator parent links as well. Generic `version=1.0.0` and
`environment=development` observation fields do not establish a deployed agent
version or a live run. Raw provider telemetry is kept private; the repository's
trace extract retains selected provenance and final contract data only.

The tool output matches invocation `411305ce-5ef3-427f-a270-700b98135f4f`,
Granite `ibm/granite-4-h-small`, reported tool latency 4189 ms. These are retained
tool measurements, not model-only or conversation latency. Business/risk schemas
and architect invoice-policy checks pass. The lead inserted three extra metadata
keys into `business_analysis` and rewrote three specialist readiness objects;
the rejected response remains rejected. All dimension scores are null, but that
does not establish correct provenance: some generated proposals are incorrectly
labelled as user statements.

The first local correction updated **risk then lead only**. These commands are
retained for reproduction after reconciling remote work:

```sh
orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/risk_analyst.yaml
orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/lead_consultant.yaml
```

That regression is now retained as run 02 and remains rejected. The next step is
the contribution-reference/validation design above, followed by a newly authorized
test when the revised implementation is ready. No contracts were relaxed and no
old outputs were cleaned up to pass. Full report acceptance remains before live
collaboration publishing or API work.

### Supported trace commands

Installed ADK **2.20.0** and current
[IBM trace CLI documentation](https://developer.watson-orchestrate.ibm.com/traces/traces_with_cli)
support read-only search and observation export. Export needs both a trace ID
and a time window. Agent-name/agent-ID search filters are deprecated and ignored;
use time/session filters and inspect actual returned metadata. API access and
trace visibility depend on the account; this review's read-only queries succeeded.

For the retained run, these UTC bounds include the observed execution:

```sh
source scripts/activate.sh
orchestrate/.venv/bin/orchestrate observability traces search \
  --start-time 2026-11-25T19:35:00 --end-time 2026-11-25T19:50:00 --limit 10
```

To inspect export flags without retrieving anything:

```sh
orchestrate/.venv/bin/orchestrate observability traces export --help
```

The export form is `observability traces export --trace-id TRACE_ID
--start-time START --end-time END --output PRIVATE_PATH.json`. Store complete
telemetry privately and retain only reviewed final contract outputs/provenance
in execution artifacts. Trace retrieval does not execute or retry agents. See
[IBM's Python trace interface](https://developer.watson-orchestrate.ibm.com/traces/traces_with_python)
for the `TracesController` used in this review. A second observation with the
tool's name can be instrumentation, not another invocation; inspect its parent,
type and actual request/output rather than counting names alone.

## Configuration and responsibilities

The lead uses IBM's native `collaborators` list. IBM documents collaborator names
in the agent specification; descriptions help a parent select a collaborator.
Imports register drafts in the active environment. See
[native agent authoring](https://developer.watson-orchestrate.ibm.com/agents/build_agent)
and [agent import](https://developer.watson-orchestrate.ibm.com/agents/import_agent).
Installed ADK source was also inspected: `AgentSpec.collaborators` accepts names,
and `AgentsController.dereference_collaborators` resolves each to an existing
draft ID and rejects absent/ambiguous matches.

| Agent file | Internal name | Responsibility | Direct tools |
| --- | --- | --- | --- |
| `lead_consultant.yaml` | `lead_consultant` | Delegate, reconcile and return a consulting draft | None |
| `business_analyst.yaml` | `business_analyst` | Business/AI value and business/organizational readiness inputs | None |
| `solution_architect.yaml` | `Untitled_Agent_1_8781x2` | Existing architect, conditional technical recommendation and v2 source references | `assess_ai_feasibility` |
| `risk_analyst.yaml` | `risk_analyst` | Risk register, proposed controls/oversight and risk-manageability inputs | None |

The architect YAML and `solution_architect.pre_tool.yaml` are unchanged. Its
native model remains `groq/openai/gpt-oss-120b` and style remains `react_core`.
Granite is the separate model used by its existing secure-connection tool.
The old locally prepared business analyst was retained at
`orchestrate/agents/baselines/business_analyst.pre_collaboration.yaml`. That is a
local preparation snapshot, not a remote export or proof of an imported agent.
The revised business analyst now uses `react_core` and structured output prompts.
New lead/risk agents use the same previously observed native model; current
tenant availability and import permissions have not been rechecked.

The requested order is business → architect → risk, because risk review should
consider the earlier findings. Order and exactly-once delegation are prompt
instructions, not a deterministic scheduler guarantee. No parallel coordination
is configured. Installed ADK only accepts `parallel` when `coordination` is set;
there is no invented `sequential` value. Specialists have no back-edges or nested
collaborators. No replacement framework or Python agent loop was added.

## Data and contracts

The lead receives the full `assessment_request.v1` intake and passes the original
context to each collaborator. The five architect/tool argument mappings remain
the exact mappings in [the assessment contract](assessment_contract.md#architect-evidence-and-citations).
Additional optional context travels separately rather than being silently
paraphrased into those tool arguments. The architect still returns only its v2
JSON; actual nested tool arguments/output must be collected independently from
available platform execution detail, not appended to the architect's schema.

Pydantic sources in `backend/app/schemas/collaboration.py` define:

- `business_analysis.v1`: business findings, business/organizational dimension
  inputs, assumptions, missing information and limitations.
- `risk_analysis.v1`: risk findings, risk-manageability inputs, assumptions,
  missing information and limitations.
- `consulting_failure.v1`: a static failure stage/code with `retryable: false`,
  used when intake or a required contribution/tool result is unavailable/invalid.

The current local lead requests `consulting_draft.v2` on success: fixed
contribution references, its own synthesis and data/technical readiness inputs.
Python validates actual children before inserting business/risk sections, three
child dimensions and the architect v2 response. The collected v1 responses remain
under legacy exact-copy validation. Cross-specialist conflicts belong in the
lead's summary, recommendations and metadata; exact source metadata is retained
in four bounded groups in assessment_report.v2. Any changed architect
approach/feasibility requires an explanation.
See [v2 assembly and its limits](contribution_references.md); completeness and
source truth still require human review.

Every readiness rating is a caller judgment under the
[heuristic rubric](scoring_rubric.md), not a scientifically validated assessment.
An actual user statement may use `request#/field_name` as its source reference;
that is a locator, not an authenticated citation or automatic proof of the rating.
Models must not invent documents/test records or reclassify their own suggestions
as non-model evidence. Missing material evidence means null with an explicit gap.
Scores, risks and client facts remain unverified. KPI targets/thresholds and
roadmap durations remain null; formal compliance is not performed.

The shared rubric text and schemas are embedded by
`scripts/sync_collaboration_contracts.py`. It writes the three new schema files
under `orchestrate/contracts/` and generated blocks inside only the new/revised
lead/business/risk YAML. It never changes the architect, calls IBM or imports an
agent. The rubric source is the initial methodology/anchors/evidence section of
`docs/scoring_rubric.md`, rather than three independently maintained copies.
These remain prompt contracts, not server-enforced decoding guarantees.

### Readiness calculation stays in Python

The lead needs per-dimension inputs, not an aggregate score. The backend already
computes the versioned weighted result when it builds the report, so this
configuration needs **no hosted scoring adapter**. Nothing claims
`calculate_readiness_score` ran in Orchestrate. Hosting that tool is deferred
until a concrete in-conversation need justifies packaging the shared code; do
not duplicate its arithmetic or import an unavailable backend package from a
single-file hosted tool. This leaves dependencies and their locks unchanged.

## Offline acceptance of retained records

`backend/app/services/collaboration_validation.py` provides:

- `validate_specialist_response(content, role=...)` for bounded, strict JSON and
  the correct specialist schema.
- `build_collaborative_report(...)` for a lead draft plus separately retained
  business, architect and risk responses and the architect's actual tool evidence.

The latter dispatches by lead version. V1 rejects changed copied sections and
readiness objects. V2 preflights child records and resolves selectors directly,
rejecting invalid children and retaining bounded source metadata. Both reject missing
records, reported failures, source/request/policy errors and unsupported architect
versions, then use common report assembly to recompute readiness/derive citations.
Raw child outputs must come from actual execution detail, never be reconstructed
from the lead's final draft. Raw lead/child/tool records remain unchanged.

These checks establish local structure and matching only. A copied file naming
an agent is not an authenticated transcript. They cannot prove actor identities,
participation, call order/count, deployed version, live versus draft environment,
client-system truth or adequate conflict reconciliation. Report provenance stays
`not_established_by_contract_validation`; successful matching never upgrades it.
Real API invocation and observed activity metadata remain future work.

## Reproduce local checks

From the repository root:

```sh
source scripts/activate.sh
python scripts/sync_collaboration_contracts.py --check
orchestrate/.venv/bin/python scripts/validate_collaboration_agents.py
python -m pytest
orchestrate/.venv/bin/python -m unittest discover -s orchestrate/tests -v
```

To regenerate after changing Pydantic schemas or the canonical rubric:

```sh
python scripts/sync_collaboration_contracts.py
python scripts/sync_collaboration_contracts.py --check
```

Local validation checks the installed ADK models, internal names, expected
collaborator topology, lack of specialist back-edges, direct tool ownership and
architect identity/model/style against its baseline. It does not query the
tenant or guarantee the provider accepts/executes these prompts. Native output
can still be malformed/truncated, fail delegation or lose details. Collect the
actual failure and diagnose before any repeat; do not repair it into passing
execution evidence.

## Initial import workflow (retained for reproduction)

Before changing remote configuration, check the intended active environment and
agent inventory. Reconcile/export any same-name business/risk/lead definitions
already present so their work is preserved. Read-only commands, not run during
this milestone:

```sh
source scripts/activate.sh
orchestrate/.venv/bin/orchestrate env list
orchestrate/.venv/bin/orchestrate agents list
mkdir -p private
orchestrate/.venv/bin/orchestrate agents export -k native -n Untitled_Agent_1_8781x2 --agent-only -o private/consultai-architect-current.yaml
```

Confirm `consultai-eu-de` is the intended target, the architect ID remains
`a3e59d45-70b9-4ad0-a8fa-a2996ba52334`, its remote definition is compatible, and
the existing tool/secure connection remain bound. If another agent already has
one of the new names, export it to a fresh local path and reconcile before an
update. Reauthenticate privately if needed; never place keys in CLI arguments.
Do not overwrite original baseline exports or assume the local architect is
the tenant's latest revision.

Once reconciled, import leaves before the lead because collaborator names are
resolved during import:

```sh
orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/business_analyst.yaml
orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/risk_analyst.yaml
orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/lead_consultant.yaml
orchestrate/.venv/bin/orchestrate agents list
```

If an import reports that the `consultai-eu-de` token is missing or expired,
refresh the existing ADK session first:

```sh
orchestrate/.venv/bin/orchestrate env activate consultai-eu-de
orchestrate/.venv/bin/orchestrate agents list
```

Enter the **Orchestrate** API key privately at the activation prompt (the local
`WXO_API_KEY` value). Do not pass it as a CLI argument or paste it into chat.
After activation/listing succeeds, retry the ordered imports above. The supplied
three failed import attempts stopped at authentication; no successful import or
agent-specification error was established by those logs.

These commands write remote configuration; they were not executed here. The
existing architect/tool do not need reimport for this milestone. A successful
import does not prove participation or a successful report. Do not point
`WXO_AGENT_ID` at the business/risk specialist: the future backend uses the
actual imported lead ID after discovery.

## Authorized draft collaboration smoke or regression

Before inference, verify actual region/project, current native model and Granite
availability, permissions, connection environment credentials and remaining
Orchestrate/watsonx.ai allowance. Obtain the user's authorization for chargeable
execution as required by the master brief. These local files do not establish
current account capacity or authorize a paid call.

Use a new **lead_consultant builder preview** conversation for the first workflow
test; label it draft. This is a new collaboration test, not a replay of the
already-passed standalone architect gate. Submit this synthetic intake as JSON:

```json
{
  "schema_version": "assessment_request.v1",
  "industry": "Retail",
  "business_problem": "Staff manually email customers seven days after an invoice becomes overdue.",
  "desired_outcome": "Reduce manual reminder work.",
  "available_data": "Invoice dates, payment status and customer email addresses; actual due-date fields and payment-term rules have not been confirmed.",
  "constraints": "Retain human oversight. An invoice becomes overdue after its due date; send one reminder seven days later. Invoice issue date alone cannot establish due date."
}
```

Retain the actual original intake, lead response, all three child responses,
nested tool arguments/output and available agent/run/environment identifiers
separately under new result filenames. Do not copy fixture data into execution
records. Do not paste secrets or unnecessary client data. If execution details
do not expose all required records, record the limit and inspect a supported
runtime/trace API rather than treating narration as evidence.

Acceptance requires observed native delegation to all three specialists, one
successful architect tool call contributing its real Granite result, exact input/
source matching, a valid consolidated draft and correct evidence handling. The
scenario lacks organizational/data validation, so unknown dimensions and a null
overall score are expected; any unsupported ratings need review. Separate initial
email dispatch failures from bounces, confirm payment/dispute/partial-payment
states, and challenge due-date assumptions. Preserve rejected outputs unchanged.

To validate collected files offline after loading them with `Path.read_text()`:

```python
request = parse_assessment_request(request_text)
evidence = load_evidence(tool_record_text)
report = build_collaborative_report(
    request, lead_text,
    business_json=business_text,
    architect_json=architect_text,
    risk_json=risk_text,
    architect_evidence=evidence,
    policy="invoice_reminders",
)
```

Imports for that snippet are `parse_assessment_request` from
`app.services.report_service`, `load_evidence` from
`app.services.synthesis_validation` and `build_collaborative_report` from
`app.services.collaboration_validation`; run with `PYTHONPATH=backend`.
Do not print raw payloads/errors to shared logs. The automated pass still needs
manual quality/provenance review and observed participation evidence.

After a passing draft collaboration, inspect current draft/live/version and
deployment dependency behavior before publishing. The installed CLI calls the
server's deployment endpoint for the selected agent; its source alone does not
prove whether the server snapshots all collaborators. Verify that in the actual
tenant. See [IBM deployment guidance](https://developer.watson-orchestrate.ibm.com/agents/deploy_agent).
Main hosted-chat execution is a separate live gate; builder preview and ADK
`chat ask` alone do not independently identify the server's selected live version.
