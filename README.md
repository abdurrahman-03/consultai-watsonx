# ConsultAI

A local prototype for early Data & AI consulting discovery. Enter a
business problem and receive an advisory approach, conditional feasibility,
proposed requirements, safeguards, candidate KPIs and confirmation gaps.
React/TypeScript and Bootstrap provide the workspace; FastAPI invokes the existing
IBM watsonx Orchestrate architect, whose Python tool calls Granite via watsonx.ai.

**Verified:** one authorized FastAPI → Orchestrate → custom tool → Granite smoke
test returned HTTP 200 on 26 November 2026. Same-run tool evidence, exact intake
matching and unchanged strict invoice source/policy checks passed. The run took
14.652 seconds excluding authentication; the tool reported 7.252 seconds.
The independently retrieved trace identifies a **draft tool-credential context**. This is
not evidence of published-live web execution or broad evaluation.

**Implemented locally:** the five-field assessment page, loading/error states,
results, Markdown/JSON downloads and a separate recorded-result viewer. Frontend
production build and backend tests pass. Browser interaction, responsive visual
QA and browser-to-IBM submission remain unverified.

## Quick start

Install Git, [uv](https://docs.astral.sh/uv/getting-started/installation/) and
Node.js matching [`.nvmrc`](.nvmrc) (24.22.3). From a new checkout:

```sh
git clone https://github.com/abdurrahman-03/consultai-watsonx.git
cd consultai-watsonx
uv sync --locked
npm --prefix frontend ci
cp -n backend/.env.example backend/.env
cp -n frontend/.env.example frontend/.env
source scripts/activate.sh
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

In a second terminal:

```sh
source scripts/activate.sh
npm --prefix frontend run dev
```

Open **http://localhost:5173**. API docs: http://localhost:8000/docs.
Use `localhost` in the browser, matching the configured CORS origin.
Select **Open recorded IBM result** for a first demo without IBM credentials or
new inference. See [environment setup](docs/setup.md) for IBM configuration and
ADK installation, and [the demo guide](docs/demo.md) for a walkthrough.

1. Select **Open recorded IBM result** for the user-provided historical
   result. This makes no inference call and does not assess current form edits.
2. Review assumptions and gaps, then download Markdown or JSON.
3. For a new assessment, configure IBM as described below, load the synthetic
   invoice example and select **Generate advisory assessment**. This makes a
   potentially chargeable IBM call with no automatic inference retry.

The server reads ignored `backend/.env`. Never copy credentials into React or
commit `.env`. Populate `WXO_INSTANCE_URL` and `WXO_API_KEY` privately, verify the
target architect ID and explicitly set
`WXO_ENABLE_ASSESSMENTS=true` after access and allowance checks. Restart the
backend after configuration changes. The adapter
supports this project's IBM Cloud IAM offering; other Orchestrate auth offerings
are not implemented. Hosted Granite credentials remain in the existing secure
Orchestrate connection `consultai_watsonx`.

The server binds to loopback. The prototype has no public-user authentication.
Do not expose the chargeable API publicly without adding appropriate access control.
A timeout can leave the upstream run running: inspect Orchestrate before retrying.

## Architecture

```mermaid
flowchart LR
    R[React + Bootstrap intake] --> F[FastAPI validation]
    F --> O[Existing native Orchestrate architect]
    O --> T[Custom Python feasibility tool]
    T --> G[watsonx.ai / Granite]
    G --> T --> O
    O --> V[Advisory schema + intake + available source checks]
    V --> D[Results + Markdown / JSON]
```

The preserved architect is `Untitled_Agent_1_8781x2`, UUID
`a3e59d45-70b9-4ad0-a8fa-a2996ba52334` in the original environment. For another
account, configure its agent UUID in `WXO_AGENT_ID` while retaining the internal
name in the YAML. The backend never bypasses it with a direct
Granite call. Orchestrate handles reasoning/tool selection; watsonx.ai serves
Granite inference. [Architecture and validation details](docs/architecture.md).

## What the evidence supports

| Evidence | Established | Limits |
| --- | --- | --- |
| [New API smoke review](evaluation/results/portfolio_api_smoke_01_review.json) | Actual FastAPI/Orchestrate/tool/Granite execution; same-run source matching; 25 trace observations | One synthetic case; draft credential context; browser submit not tested |
| [Earlier live integration review](evaluation/results/retail_invoice_live_v2_01_review.json) | User-provided hosted-live arguments, tool output and architect synthesis; local strict checks pass | No independent live replay/version proof |
| [Native specialist Preview review](evaluation/results/retail_invoice_collaboration_03_review.json) | Independently retrieved business, architecture and risk participation | Consolidated report rejected; no accepted readiness score |

The sample uses deterministic automation because the business task is fixed-rule.
The application assesses a proposed solution; it does not send invoice reminders.
Generated advice is not client-ready evidence. Assumptions about consent,
regulatory restrictions, payment state and KPI timing require confirmation.
Pydantic validates structure; source matching compares retained records; neither
proves factual accuracy or semantic completeness.

The existing native multi-agent implementation, deterministic scoring and full
report contracts remain experimental and preserved. They are not prerequisites
for this advisory page. No charts, numeric readiness scores or simulated agent
activity are displayed. No new infrastructure or dependencies were added.

## Offline checks

Install ADK dependencies first with `uv sync --project orchestrate --locked`.

```sh
source scripts/activate.sh
python -m pytest
orchestrate/.venv/bin/python -m unittest discover -s orchestrate/tests -v
npm --prefix frontend run build
python scripts/sync_architect_contract.py --check
python scripts/sync_assessment_contracts.py --check
python scripts/sync_collaboration_contracts.py --check
```

Established baseline: **335 backend tests**, **16 offline ADK/tool tests**, all three
contract-sync checks and the frontend production build passed.
Publication verification is recorded in [the roadmap](docs/roadmap.md).

These checks run offline. Generation requires IBM network access, credentials,
permissions and allowance. `/api/health` is process health only;
`/api/runtime` reports configuration flags without probing IBM.

See the [actual sample assessment](docs/sample_assessment.md),
[demo guide](docs/demo.md), [roadmap](docs/roadmap.md),
[evaluation publication notes](evaluation/README.md), and
[original tool integration guide](docs/watsonx_tool_integration.md).
