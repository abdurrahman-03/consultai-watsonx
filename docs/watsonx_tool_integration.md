# Orchestrate → Python tool → watsonx.ai integration

**Current status: successful live integration is user-evidenced and locally validated.**
`evaluation/results/retail_invoice_live_v2_01_review.json` links the actual live
arguments/output and final v2 JSON, invocation
`aefc44f3-6e9f-4f9b-82c6-8ff45c59bd15`, Granite `ibm/granite-4-h-small`, reported
tool latency 4718 ms. Full offline invoice-policy validation and hosted-tool
schemas pass; all three references resolve. This was not independently rerun,
and deployment-version metadata/runtime traces were not retrieved. Client-report
quality caveats remain in the review. Do not repeat the successful live smoke
merely to recheck it; next develop readiness scoring and native collaboration.

Live credential storage was subsequently confirmed by read-only metadata (both
draft/live flags true). The failure and draft sections below are retained as
historical troubleshooting and reproduction instructions, not current blockers.

**Current live blocker:** the user-reported deployed-chat team-credential error
is explained by read-only metadata: `consultai_watsonx` has credentials set in
draft, but **not live**. See
`evaluation/results/retail_invoice_live_team_credentials_failure_01.json` and the
[credential recovery steps](#team-credential-authentication-failure). No live tool
success is established and no watsonx.ai key was found invalid by this check.

The latest additional run is explicitly **builder preview/draft**, confirmed by
the user: `evaluation/results/retail_invoice_runtime_v2_01_review.json`. It passes
offline validation after correcting two omitted scalar reference fields in the
local v2 schema. Live deployment/execution are still unverified. Its raw Granite
KPI targets are unsupported, and the due-date derivation assumption needs
confirmed payment terms. These are manual-review caveats, not verified facts.

**Current status: v2 draft contract validation passed on supplied execution evidence.**
The actual arguments/output, final JSON and manual caveats are retained under
`evaluation/results/retail_invoice_draft_v2_01_{tool,response,review}.json`.
All three references resolve exactly, and the actual input/assessment pass hosted
schemas. Live execution remains unverified. Resume at section 6; no repeated
draft inference is needed merely to recheck this record. Remaining timing wording
and provider-event measurement caveats are recorded in the review.

The sections immediately below describe earlier attempts and local revisions.

Newest draft: `evaluation/results/retail_invoice_draft_structured_02_review.json`
records one remaining v1 quotation mismatch; due-date/timezone confirmations and
retry-count deferral now pass independent checks. The proposed inbox-delivery KPI
still needs measurement qualification. The local prompt now requests **v2 field/index
references**, with deterministic text resolution, instead of copied quotations.
This v2 revision is not imported or behaviorally verified. See the
[contract guide](architect_synthesis_contract.md#why-v2-uses-references) before a new run.

Latest structured draft: actual input/output and final JSON are retained under
`evaluation/results/retail_invoice_draft_structured_01_{tool,response,review}.json`.
Tool and response schemas pass, but offline acceptance fails on joined source
quotations; review also identifies missing due-date/payment-term confirmation
and an unsupported retry count. Small local prompt/validator refinements now
address those issues; they have not been imported or behaviorally verified.
Follow the [contract guide](architect_synthesis_contract.md) before one new
authorized draft regression. Live deployment remains pending.

Current result: the user supplied a successful draft tool execution with Granite
`ibm/granite-4-h-small`, invocation `6485f1ea-2914-45ce-bba6-ffa14187aff9`, and
reported tool latency 4758 ms. Its input and assessment passed local schema
validation. The provenance-labelled record is
`evaluation/results/retail_invoice_draft_tool.json`. The user subsequently supplied
the architect's final reply: its matching model/invocation reference and incorporated
findings evidence draft synthesis. That reply also contains substantive quality
errors. Local instructions have been corrected; behavior after this change and
live deployment/execution remain unverified. Earlier setup commands below remain
for reproducibility; see the latest follow-up before repeating any commands.

Latest follow-up: another supplied draft result, invocation
`28f60ba3-c6a1-45fe-82e9-b49f732b4f26`, passes assessment-schema validation and is
incorporated in the supplied final reply, but still fails content acceptance.
See `evaluation/results/retail_invoice_draft_regression_01_review.json`.
Its actual tool input and tested revision were not supplied/confirmed. A read-only
export at that point confirmed the remote instructions matched the then-local
prose architect revision.
The [structured synthesis contract](architect_synthesis_contract.md) now implements
the next local correction: Pydantic schema, schema-driven JSON instructions and
offline evidence/policy validation. This changes the YAML again; it has not been
imported or executed remotely. Follow that guide for local checks, then reconcile
remote edits and import the changed architect for one authorized regression.
Live execution remains unverified.

Native agent execution passed according to the user's test. This milestone adds
a separate, real watsonx.ai call to the existing architect. The agent's native
model stays `groq/openai/gpt-oss-120b`; the custom tool uses the configured Granite
model, currently verified as `ibm/granite-4-h-small`.

## Resume here: correct and verify final synthesis

The original reply is saved in
`evaluation/results/retail_invoice_draft_architect_response.md`; its provenance and
manual review are in `evaluation/results/retail_invoice_draft_synthesis_review.json`.
The original tool record remains unchanged, including its historical evidence flags.

The reply used Granite's result but then introduced an incorrect invoice-date
trigger, unsupported KPI targets/alert thresholds and a two-week delivery estimate.
It omitted reconciliation and duplicate prevention and overstated readiness/risk.
This separates two conclusions: draft integration is evidenced, while final-answer
quality needs correction. A valid tool response does not constrain the architect's
subsequent free-text generation.

`orchestrate/agents/solution_architect.yaml` now explicitly applies evidence rules
to final synthesis, requires due-date clarification and operational safeguards,
and qualifies feasibility. This is a local prompt change, not a demonstrated
behavioral fix. The native model, tool, secure connection and baseline are unchanged.

1. Confirm `consultai-eu-de` is active. Review the remote architect in the UI and
   reconcile any edits made since its export before importing the revised YAML.
   Preserve internal name `Untitled_Agent_1_8781x2`.
2. Import only the revised architect; the tool and its dependencies need no
   reimport for this instruction change:

   ```sh
   source scripts/activate.sh
   orchestrate/.venv/bin/orchestrate env list
   orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/solution_architect.yaml
   ```

3. Before another execution, confirm the actual watsonx.ai region/project,
   `ibm/granite-4-h-small` availability, permissions and remaining allowance in
   the account. The user must authorize any chargeable action. This regression
   consumes both Orchestrate and watsonx.ai allowance.
4. In a **new draft preview conversation**, submit the original input below.
   Keeping invoice dates ambiguous tests whether the revised architect identifies
   the missing due-date information rather than inventing it:

   > Industry: Retail. Business problem: Staff manually email customers seven days
   > after an invoice becomes overdue. Objectives: reducing manual work. Available
   > data: invoice dates, payment status, customer emails. No constraints supplied.
   > Assess technical feasibility using assess_ai_feasibility and return architect_synthesis.v2 JSON.

5. Retain the new actual tool input/output and final JSON reply, separately from
   the original evidence. Run the offline validator described in the
   [contract guide](architect_synthesis_contract.md#run-locally), with those actual
   response/evidence paths and `--policy invoice_reminders`. A passing CLI summary
   is necessary but not sufficient; inspect the execution details and review:

   | Check | Acceptance |
   | --- | --- |
   | Tool execution | One successful `assess_ai_feasibility` call; actual input preserved; valid assessment and fresh invocation ID |
   | Synthesis | Cites the new model/invocation; incorporates findings and explicitly qualifies any disagreement |
   | Reminder logic | Asks for due dates/payment terms and timezone; never substitutes invoice issue date |
   | Evidence | Candidate KPIs only; no invented targets, alert thresholds, ROI or delivery estimates |
   | Operations | Reconciliation before send, duplicate prevention, bounded retries and failure handling are design requirements |
   | Claims | Feasibility is conditional on assumptions; no unsupported production-readiness, low-risk or inbox-delivery claims |
   | Scope | Existing billing/email/scheduler capabilities investigated before prescribing a new stack |

If any check fails, retain the response and diagnose it before another run. Do
not mark the prompt fix verified based on local YAML validation. After the draft
regression passes, proceed to live configuration/deployment in section 6.

## Prepared files

- `orchestrate/tools/watsonx_inference.py`: `assess_ai_feasibility`, secure connection
  retrieval, bounded inputs, IBM SDK inference, strict JSON validation and redacted errors.
- `orchestrate/tools/requirements.in`: direct hosted dependencies.
- `orchestrate/tools/requirements.txt`: generated exact direct/transitive pins for
  the hosted tool. The ADK runtime supplies the decorator and connection APIs.
- `orchestrate/connections/consultai_watsonx.yaml`: credential-free connection metadata.
- `orchestrate/agents/solution_architect.yaml`: prepared update using the existing
  internal agent name; adds the tool and invocation instructions.
- `orchestrate/agents/baselines/solution_architect.pre_tool.yaml`: original export
  before tool attachment, preserved for review/recovery.

Codex has only changed local files. The user's successful draft result evidences
hosted execution; Codex has not independently re-exported the updated remote
definition. The revised synthesis instructions have not been imported by Codex,
and no new cloud inference was executed during this work.

## 1. Confirm the target and create the connection definition

Run from the repository root:

```sh
source scripts/activate.sh
orchestrate/.venv/bin/orchestrate env list
orchestrate/.venv/bin/orchestrate connections import -f orchestrate/connections/consultai_watsonx.yaml
```

Confirm `consultai-eu-de` points to your intended instance and is active. If its
token has expired, activate it again using the private credential prompt.
The YAML configures **key-value / team** credentials for draft and live. It does
not contain or upload secret values. Team credentials are shared with authorized
users of the connection. This key-value connection uses team credentials;
member-specific credentials would require a separately supported design.

## 2. Enter watsonx.ai credentials in Orchestrate

In your Orchestrate instance, locate team credentials for `consultai_watsonx`.
Current IBM SaaS documentation places team credential management under
**Manage → Security** (Security control center); some interfaces expose
**Manage → Connections**. Use the connection's credential editor and select
the draft environment for builder testing, or **live** for deployed chat.
Add these exact lowercase key names:

| Connection key | Value to copy locally from `backend/.env` |
| --- | --- |
| `api_key` | `WATSONX_API_KEY` |
| `project_id` | `WATSONX_PROJECT_ID` |
| `url` | `WATSONX_URL` — watsonx.ai regional endpoint |
| `model_id` | `WATSONX_MODEL_ID` — currently `ibm/granite-4-h-small` |

Use the **watsonx.ai** key and URL, not `WXO_API_KEY` or `WXO_INSTANCE_URL`.
Save the connection. Credentials stay in Orchestrate; the tool receives them
through `connections.key_value("consultai_watsonx")`. Never paste credentials
into an agent prompt, YAML, the tool source or a chat message.

Configure the same key names in the connection's live environment before you
deploy/test the live agent. Draft and live credentials are separate.

### Team-credential authentication failure

The main-chat failure in this project was diagnosed using metadata, without
retrieving secrets: draft `credentials_set: true`, live `credentials_set: false`.
Configure **live** on the existing `consultai_watsonx` connection, keeping
key-value authentication and team scope. Privately enter the four keys listed
above, using watsonx.ai credentials, then save/complete authentication; a skipped
credential setup does not activate the connection. No tool/agent code change or
key rotation is justified by this missing configuration alone.

Recheck non-sensitive connection status before another execution. Installed ADK
supports `orchestrate/.venv/bin/orchestrate connections list --env live`; this
reports whether credentials are set, not whether watsonx.ai inference succeeds.
Do not use verbose output or CLI credential arguments to share secret values.
Once stored, start a new deployed main-chat conversation for one authorized test.

If the same message occurs in builder Preview, IBM separately documents a
preview limitation around entering team credentials. That documented issue is
not the diagnosis for the user-confirmed main-chat attempt here. Do not assume
the error proves tool execution reached the IBM SDK; retain any actual tool
result/error code or sanitized platform error metadata if recovery fails.

References: [IBM credential management](https://www.ibm.com/docs/en/watsonx/watson-orchestrate/base?topic=credentials-managing-app),
[ADK connection environments](https://developer.watson-orchestrate.ibm.com/connections/build_connections),
and [preview team-credential limitation](https://www.ibm.com/docs/en/watsonx/watson-orchestrate/base?topic=limitations-using-orchestrate-chat).
IBM credential-management search text was available; direct retrieval of that
IBM page returned 403 in the research tool. ADK connection documentation and
the installed CLI/source were also checked; the tenant's credential editor has
not been operated by Codex.

## 3. Import the Python tool

```sh
orchestrate/.venv/bin/orchestrate tools import \
  -k python \
  -f orchestrate/tools/watsonx_inference.py \
  -r orchestrate/tools/requirements.txt \
  --app-id consultai_watsonx

orchestrate/.venv/bin/orchestrate tools list
```

The tool declares `expected_credentials` and explicitly binds the same app ID
at import. Only the single tool file is uploaded; do not use the repository root
as a package root because it contains your local `.env` and environments.

IBM installs hosted dependencies server-side and can enforce a tenant-specific
package/version allowlist. Local installation is not proof that this tenant will
accept them. If import/deployment rejects a dependency, retain the exact error;
we must align the pins with the supported runtime and retest. Do not remove
validation or replace the service call with a fabricated result.

## 4. Attach it to the existing architect

```sh
orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/solution_architect.yaml
```

This updates the existing internal agent `Untitled_Agent_1_8781x2` while preserving
its display name. It adds `assess_ai_feasibility` and instructions to call it once
for business-case assessments, incorporate the validated result and surface any
error without pretending Granite verification succeeded. This file is based on
the earlier export; if you have changed the agent in the UI since then, reconcile
those changes before importing so they are not overwritten.

## 5. Verify draft tool execution

In the architect's builder preview/test panel, start a new conversation and send:

> Industry: Retail. Business problem: Staff manually send reminder emails seven
> days after an invoice becomes overdue. Desired outcome: reduce manual reminder
> work. Available data: invoice due dates, payment status and customer email
> addresses. Constraints: use the existing billing and email platforms. Assess
> technical feasibility using assess_ai_feasibility and incorporate its result.

This consumes Orchestrate and watsonx.ai allowance. Inspect the actual tool-call
details/trace in the UI; narration alone is not evidence. Verify:

- The executed tool is `assess_ai_feasibility`, with the correct scenario inputs.
- Tool output has `status: success`, `source: watsonx.ai`, the configured Granite
  `model_id`, a unique `invocation_id`, measured `latency_ms` and validated `assessment`.
- The report uses the tool findings, identifies deterministic automation as the
  appropriate approach, and does not invent readiness scores or client evidence.

Keep the non-sensitive tool result and final response for review. A connection
checkmark, successful import or an agent saying "I called Granite" is insufficient.
`invocation_id` is generated by this tool for correlation; it is not an IBM service
request ID. `latency_ms` includes connection/configuration, client initialization,
authentication, SDK validation and inference; it is not pure model generation time.

If status is error, record the code (`connection_configuration`, `authentication`,
`permission_denied`, `rate_limit`, `timeout`, `invalid_model_output`,
`truncated_output` or `service_failure`) and inspect that stage. Do not rerun
repeatedly without diagnosing the failure.

## 6. Deploy and verify the live version

After the revised draft synthesis passes, configure and verify the live connection
credentials privately. Draft and live connection configuration are separate
([IBM connection documentation](https://developer.watson-orchestrate.ibm.com/connections/build_connections)).
Confirm the intended active environment before deployment:

```sh
source scripts/activate.sh
orchestrate/.venv/bin/orchestrate env list
orchestrate/.venv/bin/orchestrate agents deploy -n Untitled_Agent_1_8781x2
```

Open the **deployed architect in hosted chat**, rather than builder preview, and
start a new conversation after confirming permission and allowance for this
additional execution. Use the same synthetic scenario, with the previously
ambiguous timing rule made explicit:

1. Leave the agent builder/Preview panel and open the main **Orchestrate Chat**.
2. In the left panel, choose **New chat** and select **solution_architect** from
   the Agents list. Verify the expected deployed agent/version where exposed.
3. If the agent is absent, check its deployment and its **Channels → Home page**
   visibility setting before executing. Do not substitute a builder-preview run.

IBM documents that preview reflects the latest draft and deployment publishes
a snapshot to live. The main-chat navigation is documented in
[Using Orchestrate Chat](https://www.ibm.com/docs/en/watsonx/watson-orchestrate/base?topic=orchestrate-using-chat),
with deployment behavior in
[Deploying agents to live](https://www.ibm.com/docs/en/watsonx/watson-orchestrate/base?topic=deploying-agents-live-environment).
Official search extracts were accessible during this review; direct page fetches
returned 403 in the research tool. The tenant's actual main-chat UI has not been
inspected here; retain the observed UI/version evidence.

> Industry: Retail. Staff manually email customers seven days after an invoice
> becomes overdue. Objective: reducing manual work. Available data: invoice
> dates, payment status and customer emails; actual due-date/payment-term fields
> still need confirmation. No constraints supplied. For this synthetic case,
> an unpaid invoice becomes overdue after its due date; the reminder is sent
> once, seven days later. Do not redefine overdue as starting seven days after
> the due date. Invoice date alone does not establish due date: require explicit
> due dates or confirmed payment terms and calculation rules. Do not invent
> missing terms. Assess using assess_ai_feasibility and return architect_synthesis.v2 JSON.

Record this as a clarified live-test input, not an unchanged replay of the
earlier draft arguments. Retain the deployment
confirmation, available version/environment metadata, actual tool input/output
and final reply. Apply the same acceptance checks as for draft.

Do not use `chat ask` alone as proof of live execution. In installed ADK 2.20.0,
`get_agent_id_by_name` resolves via `get_draft_by_name`; `RunClient.create_run`
sends the agent ID without an explicit live environment/version selector, and
`chat ask --help` exposes no such selector. This does not establish the server's
chosen version. Deployment success also does not prove a live tool call succeeded.
If the hosted UI cannot expose enough execution detail, keep live verification
pending and inspect the supported runtime API before implementing an API probe.

Complete this milestone only after the corrected synthesis and a real **live**
Orchestrate → tool → watsonx.ai call are evidenced. Do not infer live success from
the existing draft record or silently relabel its environment.

## Local verification and design limits

```sh
orchestrate/.venv/bin/python -m unittest discover -s orchestrate/tests -v
python -m pytest
```

14 offline tool tests passed, covering success provenance, schema declaration,
invalid inputs, missing/malformed connections, non-IBM endpoint rejection, malformed
or truncated output, timeouts, auth/permission/rate failures and log redaction.
All test payloads and mocked SDK results are synthetic, not live integration evidence.
The updated native-agent spec also passes the installed ADK's validator.

The tool uses prompt-based JSON generation with strict Pydantic acceptance, not
server-enforced constrained decoding. It performs one assessment call with SDK
inference retries disabled (`max_retries=0`). HTTPX timeouts are 10s connect and
45s for other network operations; these are per-operation timeouts, not a total
end-to-end deadline. No retry is performed by the tool after a failure. The existing
SDK's raw exception-body logger is redacted within this invocation's context;
the tool's own log contains only correlation, status, latency and error code.

The endpoint validator currently supports standard IBM Cloud watsonx.ai regions,
and requires a Granite model and UUID project ID. AWS watsonx.ai, private endpoints
and custom IAM are not configured by this implementation. Readiness scoring and
specialist collaboration belong to the following milestone.

If changing tool dependencies, regenerate the hosted pins with:

```sh
source scripts/activate.sh
uv pip compile orchestrate/tools/requirements.in --output-file orchestrate/tools/requirements.txt --python-version 3.12 --system-certs --no-header
```

## Official references

- [Python tools and expected credentials](https://developer.watson-orchestrate.ibm.com/tools/create_tool)
- [Connection definitions and draft/live credentials](https://developer.watson-orchestrate.ibm.com/connections/build_connections)
- [Hosted Python dependencies](https://developer.watson-orchestrate.ibm.com/tools/python_dependency_management)
- [IBM SDK HTTP client configuration](https://ibm.github.io/watsonx-ai-python-sdk/v1.9.1/httpx_configuration.html)

The installed SDK 1.9.1 constructor signatures and ADK 2.20.0 import/connection
APIs were inspected directly. The originally attempted Python-tool documentation
URL was unavailable; the current `tools/create_tool` page was accessible and used.
