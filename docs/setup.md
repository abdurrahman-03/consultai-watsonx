# Development setup

Run shell commands from the repository root. The commands below use bash/zsh on
macOS or Linux; Windows users can use WSL. Native Windows activation is not covered.
The repository works first as a recorded-result demo without IBM credentials.

## Install locked dependencies

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), Git and
Node.js matching `.nvmrc` (24.22.3). Python is pinned by `.python-version` (3.12.13);
uv can install the required Python when creating the environment.

```sh
git clone https://github.com/abdurrahman-03/consultai-watsonx.git
cd consultai-watsonx
uv sync --locked
npm --prefix frontend ci
source scripts/activate.sh
python --version
node --version
npm --version
```

The backend and ADK use separate Python environments. To develop/import agents or
run offline hosted-tool tests, install the ADK environment as well:

```sh
uv sync --project orchestrate --locked
orchestrate/.venv/bin/orchestrate --help
```

Keep root and ADK `pyproject.toml`/`uv.lock`, frontend manifests/lock and hosted
`orchestrate/tools/requirements.in`/`requirements.txt` committed. Hosted tool pins
are separate from the ADK development lock. Virtual environments, dependencies,
runtime downloads and caches are ignored and must be recreated after cloning.

The activation helper activates `.venv` before selecting Node so repeated
activation preserves Node on PATH. It supports an ordinary Node installation,
and optionally an extracted runtime in `.tools/node-v<VERSION>-<PLATFORM>/` for
macOS/Linux arm64 or x64. It does not install Node or change global shell profiles.
If no local runtime exists, install/select the version in `.nvmrc` using your
normal Node installation method. Do not reuse an archive for another platform.

References: [IBM ADK installation](https://developer.watson-orchestrate.ibm.com/getting_started/installing),
[watsonx.ai SDK](https://ibm.github.io/watsonx-ai-python-sdk/),
[Node downloads](https://nodejs.org/en/download), [Vite](https://vite.dev/guide/).

## Start with the recorded-result demo

Create local configuration files without overwriting existing values:

```sh
cp -n backend/.env.example backend/.env
cp -n frontend/.env.example frontend/.env
```

Leave IBM keys and instance URL blank and keep `WXO_ENABLE_ASSESSMENTS=false`.
The frontend configuration contains only a public API base URL. Vite exposes
`VITE_` variables to the browser; IBM secrets must never be placed there.

```sh
source scripts/activate.sh
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

In a second terminal, from the repository root:

```sh
source scripts/activate.sh
npm --prefix frontend run dev
```

Open **http://localhost:5173** and choose **Open recorded IBM result**. This loads
historical synthetic-case evidence without an IBM request. It does not assess
form edits. API docs are at http://localhost:8000/docs. The current frontend has
an assessment form, advisory results, provenance and Markdown/JSON downloads.
Browser click-through, responsive visual QA and download interaction remain open.

`GET /api/health` reports process health, with IBM connectivity unverified.
`GET /api/runtime` reports configuration flags without probing IBM. If changing
`APP_PORT`, also change the uvicorn command and frontend API URL. Set
`FRONTEND_ORIGIN` to the exact browser origin used for CORS.

## Configure IBM generation

The backend adapter supports IBM Cloud IAM Orchestrate instances. Access to
watsonx.ai does not establish Orchestrate access. Populate `backend/.env` privately:

- `WXO_INSTANCE_URL`: the instance endpoint from Orchestrate API details.
- `WXO_API_KEY`: its documented API credential, kept server-side.
- `WXO_AGENT_ID`: the actual architect UUID in the selected environment. The
  example/default UUID identifies the original environment; another account must
  supply its own imported agent ID. Preserve internal name `Untitled_Agent_1_8781x2`.
- `WXO_ENABLE_ASSESSMENTS=true`: enable only after target, permission and allowance checks.

The architect must have `assess_ai_feasibility` bound to secure connection
`consultai_watsonx`. Its watsonx.ai API key, project, regional URL and available
Granite model belong in that hosted secure connection. Local `WATSONX_*` values
are used by the separate `test_watsonx.py` probe, not by the frontend. Follow the
[tool integration guide](watsonx_tool_integration.md) for connection/tool setup.

Before any chargeable inference or paid provisioning, confirm actual region,
project/service association, model availability, permissions and allowance and
obtain authorization. Offline installation/tests do not authorize cloud calls.
Restart the backend after editing configuration. Generation has no automatic
inference retry; a timed-out upstream run may continue. Inspect it before retrying.
Keep the server on loopback; public-user authentication is outside this MVP.

## Optional ADK authentication and discovery

The ADK CLI does not automatically load application `.env` credentials. Register
an environment using the documented instance URL, then enter its API key at the
CLI's private prompt. For this project's IBM Cloud IAM offering:

```sh
source scripts/activate.sh
orchestrate/.venv/bin/orchestrate env add -n consultai -u "YOUR_INSTANCE_URL" --type ibm_iam
orchestrate/.venv/bin/orchestrate env activate consultai
orchestrate/.venv/bin/orchestrate env list
orchestrate/.venv/bin/orchestrate models list
```

Replace `YOUR_INSTANCE_URL` before running the command; do not put a key in
command arguments. Model discovery is a remote read, not proof of inference.
Inspect/reconcile existing remote definitions before importing same-name agents.
See [native agent setup](../orchestrate/README.md) and
[IBM environment documentation](https://developer.watson-orchestrate.ibm.com/environment/initiate_environment).

If a URL/key change leaves stale cached credentials or HTTP 403, use a fresh
ADK environment name and authenticate again. Confirm the key owner's access to
the intended instance with its administrator; avoid broad account-wide roles.
The adapter does not implement other Orchestrate authentication offerings.

## Offline checks

```sh
source scripts/activate.sh
python -m pytest
orchestrate/.venv/bin/python -m unittest discover -s orchestrate/tests -v
npm --prefix frontend run build
python scripts/sync_architect_contract.py --check
python scripts/sync_assessment_contracts.py --check
python scripts/sync_collaboration_contracts.py --check
orchestrate/.venv/bin/python scripts/validate_collaboration_agents.py
```

These checks do not run `test_watsonx.py` or make inference calls. That standalone
script is a live probe requiring separate authorization. See the [roadmap](roadmap.md)
for verified scope and remaining work, and [demo guide](demo.md) for the local walkthrough.
