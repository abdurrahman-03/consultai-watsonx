**Supplied facts (from the user)**  
- **Industry:** Retail  
- **Business problem:** Staff currently send a manual email to each customer **7 days after an invoice becomes overdue**.  
- **Objective:** Reduce the amount of manual work required for these reminders.  
- **Available data:** Invoice dates, payment‑status flag, customer email addresses.  
- **Constraints:** None were provided.  

**Granite feasibility assessment (model `ibm/granite-4-h-small`, invocation `28f60ba3‑c6a1‑45fe‑82e9‑b49f732b4f26`)**  

| Finding | Details |
|---|---|
| **Recommended approach** | **deterministic_automation** (rule‑based scheduled script/workflow) |
| **Key architecture components** | Scheduler (cron / cloud‑scheduler), query script / workflow, email service (SMTP or API) |
| **Assumptions** | • Email addresses are correct and up‑to‑date  <br>• No legal / compliance restrictions on automated payment reminders |
| **Data requirements** | Invoice creation date, payment‑status (or overdue flag), customer email |
| **Implementation steps** | 1. Define “overdue” (e.g., invoice due date + 7 days)  <br>2. Write a query / script that returns invoices meeting that condition  <br>3. Build email payload (subject, body, invoice details)  <br>4. Connect to an email‑delivery service (SMTP, SendGrid, SES, etc.)  <br>5. Schedule the script to run daily (or hourly)  <br>6. Test with a small data set, validate content and delivery  <br>7. Deploy and monitor |
| **Limitations** | • No handling of partial payments, disputes, or multi‑currency invoices  <br>• Personalisation limited to basic invoice fields  |
| **Missing information** | • Exact email content/template (tone, branding, legal disclaimer)  <br>• Existing email‑delivery infrastructure or preferred provider |
| **Risks** | Data‑quality (missing/invalid emails), spam‑complaint risk, scheduler downtime |
| **Technical KPIs** | • Automation success rate (percentage of scheduled emails sent)  <br>• Latency (time from overdue‑date + 7 days to actual send)  <br>• Error rate (failed deliveries, bounces) |

**My assessment (building on the Granite output)**  

### 1. Recommendation
Implement a **deterministic automation** solution: a lightweight scheduled job that queries the invoicing database for invoices whose *due date* is ≥ 7 days in the past and whose payment status is still “unpaid”, then sends a templated reminder email to the stored customer address.

No machine‑learning or generative‑AI components are required because the rule is simple and fully specified by the data you already have.

### 2. Data requirements (validated)
| Required field | Source | Notes |
|---|---|---|
| Invoice ID | Invoicing system | Unique key for logging |
| Invoice date / due date | Invoicing system | Needed to compute “overdue + 7 days” |
| Payment status (paid/unpaid) | Invoicing system | Must be current at run time |
| Customer email | Customer master / invoicing system | Must be validated / normalized |

If any of these fields are missing or stored in separate systems, a data‑integration step (ETL or view) will be needed before the automation can run.

### 3. Implementation steps (high‑level)

1. **Define the overdue rule**  
   - Compute `overdue_date = invoice_due_date + 7 days`.  
   - Select rows where `today >= overdue_date` AND `payment_status = 'unpaid'`.

2. **Create the query / extraction layer**  
   - Prefer a read‑only database view or materialised view that returns the fields above plus any needed invoice totals.

3. **Build the email generator**  
   - Use a templating engine (e.g., Jinja2, Mustache) to inject invoice number, amount, due date, and a polite reminder message.  
   - Include a clear opt‑out/unsubscribe link if required by local regulations.

4. **Integrate with an email service**  
   - If you already have an SMTP server, configure it with proper SPF/DKIM.  
   - Otherwise, consider a cloud provider (Amazon SES, SendGrid, Mailgun) for higher deliverability and bounce handling.

5. **Schedule the job**  
   - Use an existing scheduler (cron on a Linux box, Azure Functions Timer, AWS EventBridge, GCP Cloud Scheduler) to trigger the script daily (e.g., at 02:00 UTC) or hourly if you want tighter latency.

6. **Logging & monitoring**  
   - Write each send attempt to a log table: invoice ID, timestamp, status (sent, bounced, error).  
   - Set up alerts on the KPIs (e.g., success rate < 95 % triggers a pager).

7. **Testing & rollout**  
   - Run against a sandbox data set first.  
   - Conduct a small pilot (e.g., 5 % of customers) to verify deliverability and tone.  
   - Gather feedback, then scale to 100 % after confirming no compliance issues.

### 4. Technical KPIs (to be measured after rollout)

- **Automation success rate** – (#emails sent successfully) ÷ (#eligible overdue invoices)  
- **Latency** – average time between the moment an invoice becomes “7‑day overdue” and the actual send timestamp  
- **Bounce / error rate** – % of emails that bounce or generate SMTP errors  
- **Manual‑intervention reduction** – count of manual reminder emails before vs. after automation  

### 5. Limitations & Open Questions (need answers)

| Issue | Why it matters | What to ask the client |
|---|---|---|
| **Email content & branding** | Determines template design, legal disclaimer, and tone. | “Do you have a predefined reminder email template or branding guidelines?” |
| **Existing email infrastructure** | Affects whether we need to provision a new service or can reuse SMTP. | “What email‑sending system does your organization currently use (SMTP server, third‑party API, etc.)?” |
| **Timezone handling** | Overdue calculations must respect the business’s local time zone. | “Which timezone should be used for due‑date calculations and scheduling?” |
| **Regulatory / opt‑out requirements** | Compliance (e.g., CAN‑SPAM, GDPR) may require unsubscribe handling. | “Are there any legal or policy constraints on automated payment reminders (opt‑out, consent, etc.)?” |
| **Partial payments / disputes** | May need to suppress reminders for invoices under dispute. | “Do you need to handle partial payments or disputed invoices differently?” |

### 6. Next steps for the client

1. Provide the missing details listed above (template, email service, timezone, compliance).  
2. Confirm the exact field names and data locations for invoice date, due date, payment status, and customer email.  
3. Approve the high‑level design and agree on a pilot scope (e.g., date range, customer segment).  
4. Allocate a small development resource (or use an internal scripting team) to implement the scheduled script and integrate with the chosen email service.  

**In summary:** The Granite assessment confirms that a deterministic, scheduled automation is technically feasible and the simplest way to meet the objective of reducing manual effort. With the outlined data, infrastructure, and a few clarifications, you can move forward to a low‑risk implementation that delivers measurable efficiency gains.
