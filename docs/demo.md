# ConsultAI demo guide

The recorded-result path needs no IBM credentials or new inference. Follow
[setup](setup.md) to install dependencies and start both local servers. Use
synthetic inputs only. Recorded results describe one historical case and do not
assess current form edits. Browser interaction QA remains pending.

## Three-minute walkthrough


Prepare both local servers and open http://localhost:5173. Complete dependency setup before the demonstration. Use synthetic information only.

| Time | Demonstration | Explain |
| --- | --- | --- |
| 0:00–0:30 | Show the five intake fields; load the synthetic invoice example | Start with the business problem, outcome and known data gaps. |
| 0:30–1:15 | Open **recorded IBM result** | This loads the exact historical result, makes no inference call and does not assess edited form data. It recommends simpler automation with conditional feasibility. |
| 1:15–1:45 | Show requirements, safeguards, KPIs and gaps | Proposals need confirmation. Targets are unset; there is no invented readiness score or simulated agent activity. |
| 1:45–2:10 | Expand provenance; download Markdown or JSON | Distinguish user-supplied historical evidence from the newer independently executed API smoke. |
| 2:10–2:40 | Show the architecture and `portfolio_api_smoke_01_review.json` | Explain Orchestrate/tool/Granite responsibilities, actual measurements and draft runtime context. |
| 2:40–3:00 | Show the retained specialist trace review and limitations | Native participation was observed; consolidated-report acceptance and broader evaluation are unfinished. |

For a fresh live-connected generation demo, first confirm current allowance and
permissions, then press **Generate advisory assessment**. This causes another
potentially chargeable call. The application does not automatically retry.
A timeout can leave an upstream run running: inspect Orchestrate before resubmitting.
Do not present a recorded result as the output of a new submission.

## Scope

The current UI uses the existing architect synthesis directly. Native specialist
participation is evidenced separately, but consolidated report acceptance and
readiness display remain experimental. See [the roadmap](roadmap.md).
