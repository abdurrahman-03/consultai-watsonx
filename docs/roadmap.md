# Project status and roadmap

Updated: 26 November 2026 (Asia/Dubai).

## Current application

React/TypeScript and Bootstrap provide a five-field intake, advisory results,
loading/error states, provenance and Markdown/JSON downloads. FastAPI validates
input, invokes the existing native Orchestrate architect and validates output.
Actual same-run tool records trigger strict source/policy validation. A separate
recorded-result endpoint loads historical synthetic-case evidence with no IBM call.

The architect uses a custom Python feasibility tool calling Granite via watsonx.ai.
The original architect identity and YAML baseline are preserved. Readiness scoring
and full specialist report contracts are implemented offline; they are experimental
and are not displayed as accepted scores/reports by the reduced application.

## Collected evidence

- One authorized FastAPI/Orchestrate/tool/Granite smoke test returned HTTP 200 on
  26 November 2026. Same-run intake/source checks passed. Its trace indicates a
  draft tool-credential context, not independently verified published-live execution.
- Earlier hosted-live integration is supported by user-provided records and
  local strict validation, without an independent replay/deployment-version trace.
- Authenticated Preview traces show business, architecture and risk participation;
  consolidated outputs failed acceptance. No accepted readiness score is claimed.
- Source matching and Pydantic shape checks do not establish source truth,
  semantic completeness, client readiness, compliance or business improvement.

See [README evidence links](../README.md#what-the-evidence-supports) and
[evaluation publication notes](../evaluation/README.md). Original local records
remain separate from explicitly documented publication copies.

## Publication preparation

- New folder/repository: `consultai-watsonx`, with an independent initial commit
  and origin `https://github.com/abdurrahman-03/consultai-watsonx.git`.
  The owner created the public GitHub repository on 26 November 2026. After
  verifying that the remote was empty, the prepared `main` branch was pushed
  successfully and configured to track `origin/main`. A subsequent remote read
  matched the local commit exactly. The published history starts fresh and
  contains no commits from the original checkout. Git authentication succeeded
  when the push ran with the required network/filesystem sandbox access.
- Personal CV, master brief, implementation journal, interview preparation,
  credentials, environments, build output and private captures are excluded.
- Public README, setup, agent instructions and demo are self-contained. Manifests,
  locks, agent baselines, synthetic fixtures and required regression evidence remain.
- Account-only metadata and absolute local paths are removed from labelled
  publication derivatives. Original model results and acceptance decisions remain.
- No open-source license has been selected. Existing dependency licenses are
  unaffected; a repository license should be chosen separately by its owner.
- Publication checks passed: 335 backend tests, 16 offline ADK/tool tests, all
  three contract-sync checks, four-agent ADK validation and the frontend build.
  Frontend dependencies were installed from the existing cache with `npm ci --offline`.
- The staged-file audit checks Markdown links, known credential patterns, exact
  configured-secret matches without printing values, excluded paths, evidence
  derivative hashes and unchanged implementation/dependencies/agent baselines.
  It passed with 170 staged files, 46 relative Markdown links and nine labelled
  metadata derivatives. Repeated activation passed in bash/zsh for the actual
  local runtime and a simulated normally installed Node on PATH.
- Tests used existing local Python/ADK environments; no fresh IBM connectivity,
  browser interaction or chargeable inference is implied. No paid provisioning
  or inference was performed for publication.

## Next milestones

1. Complete browser interaction, responsive visual QA and download verification.
2. Verify explicit published-live runtime selection against supported IBM API
   and trace evidence before making that claim; obtain inference authorization.
3. Evaluate broader synthetic cases, including no-AI and insufficient information,
   recording actual outcomes without fabricated scores or success rates.
4. Resolve native specialist contribution/report failures while retaining strict
   evidence and gap-first readiness contracts and unchanged rejected history.
5. Add access controls before considering a publicly reachable chargeable API.
