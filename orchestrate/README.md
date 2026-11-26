# Orchestrate native-agent milestone

The current web application invokes the existing architect directly; see the
[application README](../README.md) and [roadmap](../docs/roadmap.md). Lead/business/risk
collaboration is experimental. The milestone notes below retain historical
outcomes and do not configure the reduced application to target the lead agent.

Completed gate: [connect the architect to watsonx.ai](../docs/watsonx_tool_integration.md).
Native execution passed per the user's test. The user supplied a successful draft
Granite tool result, saved and schema-validated under `evaluation/results/`.
The latest user-supplied **live** tool input/output and v2 synthesis pass offline
schema, source-reference and invoice-policy validation. See
`evaluation/results/retail_invoice_live_v2_01_review.json` from the repo root for
provenance and quality caveats. No independent replay or deployment-version trace
was collected for that older live gate. Offline scoring/report contracts are now
complete. The first native lead/business/risk draft run is independently evidenced
by an authenticated trace, with valid child outputs but a rejected consolidated
lead report. A newer trace contains the lead/risk clarification markers, but
numeric risk scoring with unresolved gaps and rewritten readiness objects still
fail acceptance. Both rejected records are retained unchanged. The local lead
now requests v2 contribution references, resolved after child preflight in Python;
see [the v2 assembly contract](../docs/contribution_references.md). Its risk/lead
updates were subsequently exercised in a new Preview run: the v2 lead schema
passes, but business readiness is invalid and report metadata would exceed its
then-current flat bound. The newer grouped report contract addresses that metadata
bound offline; child acceptance remains unresolved. Actual records and diagnostics
are retained in run 03's review.
Use the [current collaboration guide](../docs/native_collaboration.md)
for roles, generated contracts, offline acceptance, import order and the first
authorized collaboration test. The architect YAML and baseline are unchanged.

Current local checks, from the repository root:

```sh
source scripts/activate.sh
python scripts/sync_collaboration_contracts.py --check
orchestrate/.venv/bin/python scripts/validate_collaboration_agents.py
orchestrate/.venv/bin/python -m unittest discover -s orchestrate/tests -v
```

The standalone-agent instructions below are historical setup/reproduction notes.
The business analyst now returns `business_analysis.v1` JSON with `react_core`
style; the earlier headings-based output is preserved only in its local
`agents/baselines/business_analyst.pre_collaboration.yaml` snapshot.

## Existing solution architect: preserved integration gate

The user created/deployed an agent with display title `solution_architect`.
Read-only discovery/export on the corrected instance found its internal name is
`Untitled_Agent_1_8781x2`, ID `a3e59d45-70b9-4ad0-a8fa-a2996ba52334`.
Its original exported baseline is `agents/baselines/solution_architect.pre_tool.yaml`; preserve its internal
name when updating it to avoid accidentally creating a second agent. The export
uses `groq/openai/gpt-oss-120b`, `react_core` style, no tools and no collaborators,
and passed the installed ADK's local validation. Export did not change the agent.
The current `agents/solution_architect.yaml` adds the tool integration. The user's
successful draft tool test supplies runtime evidence. A later read-only export
checked the prose revision; the v2 runtime evidence is user-supplied, and Codex
has not independently rerun inference or retrieved its trace.

The original native execution and draft tool execution have already passed per
the user's supplied evidence; do not repeat those setup tests. The original final reply
cites the matching Granite invocation but uses invoice issue date as the reminder
trigger and invents KPI targets and a delivery estimate. See
`evaluation/results/retail_invoice_draft_synthesis_review.json` from the repo root.
The current architect uses the v2 JSON contract with deterministic source
references and preserves identity/model/tool. The first supplied v2 draft now
passes its offline checks. A later supplied live run also passes; no repeat smoke
is needed. Section 6 of the [integration guide](../docs/watsonx_tool_integration.md#6-deploy-and-verify-the-live-version)
remains for reproducibility and future deployment verification.
Do not overwrite the architect definition with the separate business analyst below.

## Prepared business analyst: later specialist

The user supplied a successful model listing after reauthentication against the
corrected instance, resolving the preceding HTTP 403 symptom. The preferred
default is `groq/openai/gpt-oss-120b`, which the first native agent,
`business_analyst`, uses. The agent has no tools or collaborators.

This definition targets the native Orchestrate runtime. Its native LLM selection is
separate from the planned custom inference tool, which will explicitly call
`ibm/granite-4-h-small` through the watsonx.ai SDK. The custom tool's draft execution
has since been evidenced, and the first supplied v2 draft passes offline checks.
The subsequent live architect gate passed on the supplied evidence above.

## Validate locally

From the repository root, using the installed ADK environment:

```sh
orchestrate/.venv/bin/python -c 'from ibm_watsonx_orchestrate.agent_builder.agents.agent import Agent; a = Agent.from_spec("orchestrate/agents/business_analyst.yaml"); print(f"Valid agent: {a.name}; model: {a.llm}")'
```

This checks the file against the installed ADK's model without a service request.
It does not verify model availability, import permissions or execution.

## Import into the verified remote environment

```sh
source scripts/activate.sh
orchestrate/.venv/bin/orchestrate env list
orchestrate/.venv/bin/orchestrate agents import -f orchestrate/agents/business_analyst.yaml
orchestrate/.venv/bin/orchestrate agents list
```

Confirm the intended corrected instance is active before importing (the
troubleshooting instructions use `consultai-eu-de`). If credentials have expired,
run `orchestrate/.venv/bin/orchestrate env activate consultai-eu-de` and use its private
key prompt. Import changes the remote agent configuration; a subsequent import
can update an existing same-name agent, so inspect the agent list if the name
is already in use.

## Execute a synthetic smoke scenario

After checking your trial allowance, run:

```sh
orchestrate/.venv/bin/orchestrate chat ask -n business_analyst "A retailer wants to email customers seven days after an invoice becomes overdue. Identify the business objective, recommend an approach, suggest candidate KPIs without inventing targets, and identify missing information."
```

This invokes the remote agent and consumes the instance's execution allowance.
The installed ADK 2.20.0 supports `chat ask` against the active environment;
`chat start` launches the local Developer Edition UI and is not needed here.
After the reply, type `exit` to leave interactive mode.

Acceptance: a real response from `business_analyst`, the six requested sections,
deterministic automation as the primary approach, no fabricated KPI targets,
and no claim that Granite or specialist collaborators were invoked. Retain the
non-sensitive response and agent ID for review. If the CLI stalls or errors,
record the error and test the imported agent in the Orchestrate UI's agent
preview/test panel; CLI invocation and any remaining direct API verification
must still be recorded separately. Do not mark the milestone complete on import alone.

To inspect agent IDs after import:

```sh
orchestrate/.venv/bin/orchestrate agents list --verbose
```

For the current reduced advisory endpoint, `WXO_AGENT_ID` identifies the existing
architect, not this business specialist. A future accepted collaborative endpoint
would target the lead separately.

## References

- [IBM native-agent authoring](https://developer.watson-orchestrate.ibm.com/agents/build_agent)
- [IBM ADK tutorial](https://developer.ibm.com/learningpaths/get-started-watsonx-orchestrate/develop-agents-adk/)

The native specification and CLI syntax were also checked against the locally
installed ADK 2.20.0. All four native specs now validate locally. The revised
business analyst, risk analyst and lead were imported per user confirmation;
their draft participation was subsequently verified through the existing trace.
Consolidated report acceptance and live collaboration remain pending. Prompt
clarifications reached a newer draft but did not establish compliant behavior;
see the current guide for retained results and the proposed next design step.
