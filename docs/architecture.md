# Reduced application architecture

```mermaid
flowchart LR
    U[Consultant] --> R[React + TypeScript + Bootstrap]
    R -->|Five-field intake| F[FastAPI + Pydantic]
    F -->|IBM Cloud IAM bearer, server-side| O[Existing Orchestrate architect]
    O --> T[assess_ai_feasibility Python tool]
    T -->|Secure Orchestrate connection| W[watsonx.ai Granite]
    W --> T --> O
    O -->|Synthesis + exposed run steps| V[Schema + intake matching]
    V -->|Tool evidence present| P[Unchanged strict source/policy validator]
    P --> R
    V -->|No tool evidence: explicitly unverified| R
    R --> D[Markdown / JSON download]
    E[Historical recorded result] -->|Separate labelled GET, no IBM call| F
```

Architect identity remains `Untitled_Agent_1_8781x2`, ID
`a3e59d45-70b9-4ad0-a8fa-a2996ba52334`. Its native model is
`groq/openai/gpt-oss-120b`; the custom tool separately invokes
`ibm/granite-4-h-small`. Do not describe the native architect itself as Granite.

The adapter follows installed ADK 2.20.0 `RunClient`: the SaaS base resolves to
`<instance>/v1/orchestrate`; create via `POST /runs`, poll via `GET /runs/{id}`.
The request uses the preserved architect UUID and no undocumented environment
selector. The 2026-11-26 smoke trace exposed **draft** tool-credential context.
Having live deployment version 3 in configuration does not prove live execution.

IBM references inspected: [runtime API](https://github.com/IBM/ibm-watsonx-orchestrate-adk/blob/main/skills/wxo-builder/references/runtime-api.md),
[instance endpoint](https://www.ibm.com/docs/en/watsonx/watson-orchestrate/base?topic=api-getting-endpoint),
[installed client source upstream](https://github.com/IBM/ibm-watsonx-orchestrate-adk).
IBM's web-integration documentation search result also identifies agent completions
and native runs; direct retrieval of that IBM Docs page returned HTTP 403 here.

## Validation boundary

`AssessmentRequest` and the original `CaseInput` provide the input contract.
The reduced endpoint supports industry, business problem, desired outcome,
available data and constraints. Other non-null optional fields from the broader
request schema return 422, avoiding silent omission. Blank optional values map to
empty strings in tool intake. No new schema replaces architect synthesis v1/v2.

The adapter requests a fresh run and does not retry inference. Polling has a total
120-second deadline. Error codes cover invalid input (422), disabled/missing
configuration (503), upstream authentication/permission and failures (502), rate/
allowance limits (503) and timeouts (504). Errors omit credentials, model text and
provider response bodies. Each assessment response/error has a generated request ID.
Health remains process-only and does not probe IBM connectivity.

A successful advisory always passes strict Pydantic shape validation and exact
intake matching. If run steps expose the actual `assess_ai_feasibility` arguments
and output, the adapter binds one call/result, matches original intake and invokes
the unchanged source/policy validator. Invoice reminders use the invoice policy;
other cases use the general policy. Failed source/policy checks reject the result.
No evidence is inferred from agent prose or replaced with historical evidence.
Absent run-step evidence is explicitly `not_collected`; such output is advisory
and cannot be described as accepted by the strict source/policy contract.

These checks cannot authenticate client facts, prove semantic completeness or
establish readiness. Generated assumptions, permissions, legal conclusions,
architecture suggestions and KPI definitions require review. Business inputs and
model output remain untrusted, and React renders them as text, not raw HTML.

## Deliberate limits

No database, Docker, Kubernetes, scoring UI, agent simulation, authentication
system or new cloud infrastructure. Bind local servers to loopback; this MVP is
not designed as a public unauthenticated chargeable inference service. Backend
credentials stay in ignored local configuration; hosted tool credentials remain
in the existing secure connection. No secrets are copied into frontend variables.

The multi-agent implementation and strict scoring/report contracts remain
experimental work outside this UI path. They have not been relaxed or replaced.
