# ConsultAI working instructions

Read `README.md`, `docs/architecture.md` and `docs/roadmap.md` before implementation.
The user's current request takes precedence over this project guidance.

- Work in small, explained milestones. The reduced advisory workspace uses the
  existing architect. Scoring and full native specialist report contracts remain
  experimental. Browser QA, explicit published-live invocation and broader
  evaluation remain open. Preserve the existing architect and distinguish
  user-provided evidence, independent trace retrieval and offline validation.
- Stack: FastAPI/Pydantic, React/Vite/TypeScript, Bootstrap/React-Bootstrap,
  watsonx.ai/Granite and native watsonx Orchestrate collaboration.
- Keep backend Python dependencies in the root `pyproject.toml`/`uv.lock`;
  ADK dependencies in `orchestrate/pyproject.toml`/`uv.lock`; frontend dependencies
  in `frontend/package.json`/`package-lock.json`. Update locks when changing them.
- Run commands from the repo root after `source scripts/activate.sh`.
  Backend: `python -m pytest`; frontend: `npm --prefix frontend run build`.
  ADK: `orchestrate/.venv/bin/orchestrate --help`.
  Hosted tool tests: `orchestrate/.venv/bin/python -m unittest discover -s orchestrate/tests -v`.
- Hosted tool pins are compiled from `orchestrate/tools/requirements.in` into
  `requirements.txt`; keep them separate from the ADK development lock.
- Preserve the existing architect's internal name `Untitled_Agent_1_8781x2`.
  Its baseline export is under `orchestrate/agents/baselines/`.
- Never read out, log, commit or put IBM secrets in frontend variables.
  Use local ignored `.env` files and IBM-supported secure tool connections.
- Before live inference, check the actual region, project, model availability,
  permissions and allowance. User action/authorization is required for paid provisioning
  or chargeable actions. Publication preparation authorizes no inference.
- Do not claim live integrations, collaboration, scores, traces or evaluation results
  without collected evidence. Process health is separate from IBM connectivity.
- Preserve the integration gates: real Granite inference, real Orchestrate execution,
  Orchestrate-to-watsonx tool call, then specialist collaboration.
- No database, Docker deployment, Kubernetes, Redis, vector DB or replacement agent
  framework in the MVP. Avoid optional packages until they solve a concrete need.
- Treat business inputs and model output as untrusted; validate structured output.
- Update `docs/roadmap.md` with actual checks, blockers and the next milestone.
- Keep personal notes and raw telemetry in ignored `private/` or `.tools/`.
  Never repair rejected historical output or present synthetic fixtures as IBM runs.
