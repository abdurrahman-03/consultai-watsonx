# Sample advisory assessment — actual synthetic API smoke

Generated on 26 November 2026 through FastAPI → existing Orchestrate architect →
custom Python tool → watsonx.ai Granite. One synthetic scenario, not a client
engagement or broad evaluation. This is a readable rendering of the unchanged
[actual response](../evaluation/results/portfolio_api_smoke_01_response.json).
No generated output has been repaired. Tool credential context was draft.

## Intake

**Industry:** Retail

**Business problem:** Staff manually email customers seven days after an invoice becomes overdue.

**Objectives:** Reduce manual work involved in sending invoice reminders.

**Available data:** Invoice dates, payment status and customer email addresses. The availability of explicit due dates or payment terms has not been verified.

**Constraints:** Not supplied

## Recommended approach

deterministic automation — conditionally feasible

Automating the overdue reminder process is straightforward with rule‑based logic using existing invoice, payment, and contact data. Feasibility is conditional on confirming the presence of due dates or payment terms, ensuring reliable email delivery instrumentation, and verifying infrastructure compatibility.

## Conditions

- Explicit due dates or payment terms must be available or derivable for each invoice.
- Email sending service must provide reliable delivery status (e.g., bounce handling).
- Scheduling infrastructure (cron, task queue) must be compatible with the organization's IT environment.

## Proposed requirements — unverified

- Access to a structured data store containing invoice dates, payment status, customer email addresses, and due dates or payment terms.
- Scheduling mechanism (e.g., cron, task queue) to trigger the reminder workflow at appropriate intervals.
- Email delivery service with bounce and delivery receipt capabilities.

## Operational safeguards — unverified

- payment reconciliation: Before sending a reminder, verify the current payment status to avoid notifying already paid invoices.
- duplicate prevention: Ensure only one reminder is sent per invoice per overdue event, tracking sent reminders in a log.
- bounded retries: Implement limited retry attempts for failed email sends, with back‑off and escalation after retries.
- failure handling: Record any email delivery failures and route them to a manual review queue for follow‑up.

## Candidate KPIs — targets and thresholds unset

- Automation coverage: Percentage of overdue invoices for which a reminder is sent automatically.
- Reminder latency: Time elapsed between invoice becoming overdue and reminder email being sent.
- Email delivery error rate: Proportion of reminder emails that bounce or fail delivery.

## Information requiring confirmation

- Explicit due dates or payment terms in the invoice data
- Existing IT infrastructure and compatibility with automation tools
- Volume of invoices and expected growth rate
- Timezone settings for due dates and reminder scheduling
- Communication policy regarding frequency and content of reminder emails

## Generated assumptions — require confirmation

- Overdue rule is a fixed 7‑day period after the due date.
- Customer email addresses are accurate and consented for email reminders.
- No regulatory constraints prevent automated invoice reminder emails.

## Generated limitations

- Solution assumes a uniform 7‑day overdue rule; changes require rule updates.
- Does not handle complex dispute or exception cases without additional logic.
- Relies on data quality; missing or inaccurate email addresses will affect effectiveness.

## Architect qualifications of Granite

- Granite marked the solution as fully feasible, but without verified due dates or payment terms the approach remains conditionally feasible.
- Granite omitted explicit mention of required operational safeguards; these are added to ensure safe deployment.

## Human review — unresolved issues

- Architect assumes accurate consented email addresses and no regulatory constraints. These are unverified assumptions, not findings.
- Due dates must follow documented terms; they cannot be inferred from invoice issue dates alone.
- Reminder latency is defined from becoming overdue, although the supplied rule triggers after seven days. Refine the denominator and timing with the client.
- Payment reconciliation only explicitly mentions paid invoices; confirm partial payments, disputes and richer payment states.
- Proposed schedulers, queues, datastores and delivery telemetry are requirements for discussion, not implemented project infrastructure.
- Tool output includes unsupported numeric KPI targets and an assumption of no communication restrictions; these are not verified client facts. Architect target fields remain null.

## Evidence and limits

Schema/intake/source checks passed. These do not establish factual accuracy or
client readiness. No readiness score or consolidated specialist report is accepted.
[Full evidence and review](../evaluation/results/portfolio_api_smoke_01_review.json).
