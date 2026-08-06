# AI Application Design Doc
*Modern AI Pro · AI Operator (L1) · Project VI — drafted 2026-08-06*
**Organisation:** a 40-person property management company

## 1. Use Case & Success Metric

**PROBLEM**  
Tenants send about 60 maintenance emails per day, and some sit unread for multiple days, delaying responses and causing urgent issues to be missed. The company needs incoming emails triaged automatically, routine questions answered from internal policy and lease documents, and urgent maintenance issues escalated within the same hour despite emails containing confidential tenant and lease information.

**USERS**  
Tenants submitting maintenance requests; property managers and maintenance coordinators reviewing triage and escalations; operations leadership monitoring response performance; IT/compliance staff overseeing access to confidential tenant and lease data.

**SUCCESS METRIC**  
By 90 days after launch, **95% of urgent maintenance emails are identified and escalated to the on-call team within 60 minutes of receipt**.

## 2. Architecture — Pattern Choice

**Architecture**

**Primary: 4. Enterprise RAG**  
Best fit because replies must be grounded in your policy and lease documents, while respecting confidentiality. Enterprise RAG gives **document-based answers**, **access control** for sensitive leases, and an **audit trail** showing what source was used in each response.

**Supporting: 2. Tool-using Agent**  
Use this to handle workflow around the answer: classify incoming emails, detect urgency, create/escalate tickets for emergencies, send acknowledgements, and route high-priority cases to staff within the hour. It can also pull live status from your maintenance system if needed.

**Why this combination**  
In plain language: one part **finds the right approved information safely**, and the other part **takes action** on it fast.

**Does NOT fit: 1. Production Chatbot**  
A chatbot is mainly for back-and-forth conversation and memory. Your problem is mostly **email triage, policy-grounded responses, and urgent escalation**, not open-ended tenant chatting.

## 3. Data Flow

### Data Flow

1. **Email received and logged**  
   A tenant’s maintenance email arrives in the shared inbox, is ingested automatically, and its key details are extracted: tenant name, address, issue type, timestamp, and any attachments.

2. **Triage and urgency detection**  
   The tool-using agent classifies the request, checks for emergency signals (for example: no heat, active leak, electrical hazard, lockout), assigns priority, and creates or updates a maintenance ticket.

3. **Policy and lease lookup via Enterprise RAG**  
   The system retrieves only the relevant approved documents—such as maintenance policies, tenant responsibilities, and the specific lease if access rules allow—and drafts a grounded response with citations/audit trail.

4. **Proposed action bundle created**  
   The system prepares a package for staff review: suggested tenant reply, priority level, recommended escalation path, cited source documents, and any operational actions such as “dispatch contractor” or “notify on-call manager.”

5. **Human approval before irreversible action**  
   A staff member reviews the proposed reply and actions, then approves, edits, or rejects them **before any email is sent, contractor dispatched, or emergency escalation is triggered**.

6. **Approved actions executed**  
   After approval, the system sends the tenant acknowledgement/reply, escalates urgent cases to the right staff member within the hour, and updates the maintenance/ticketing system.

7. **Human sees final result and audit trail**  
   Property staff see the completed ticket record in their queue, including the final response sent, urgency decision, escalation status, and the exact documents used to support the answer.

## 4. Cost Estimate

## Cost Estimate

### Assumptions
- **Volume:** ~60 maintenance emails per day
- **Monthly volume assumption:** 30 days/month → **1,800 items/month**
- **Model usage per AI call:** **~2,000 tokens** total (prompt + answer)
- **Token price:** **$1 per 1,000,000 tokens**
- **Assumed AI calls per item processed:** **3 calls per email**
  1. **Triage/classification** — identify request type, urgency, and whether escalation is needed  
  2. **Policy/knowledge-grounded response draft** — generate a reply using company policies and lease/maintenance guidance  
  3. **Final check/formatting** — confirm tone, extract structured fields, and prepare escalation summary if urgent  

This is a practical planning assumption; actual usage could be lower if some steps are combined.

### Estimated monthly usage
- **Items/month:** 1,800
- **Calls/item:** 3
- **Calls/month:** **5,400**
- **Tokens/call:** 2,000
- **Tokens/month:** **10,800,000**
- **Cost/month:** **$10.80**

### Estimated usage at 10x volume
- **Items/month:** 18,000
- **Calls/item:** 3
- **Calls/month:** **54,000**
- **Tokens/month:** **108,000,000**
- **Cost/month:** **$108.00**

### Summary table

| Scenario | Items/month | Calls/item | Calls/month | Tokens/month | Estimated cost/month |
|---|---:|---:|---:|---:|---:|
| Current volume | 1,800 | 3 | 5,400 | 10,800,000 | **$10.80** |
| 10x volume | 18,000 | 3 | 54,000 | 108,000,000 | **$108.00** |

Even allowing for additional infrastructure, monitoring, and secure document handling, the AI usage cost is negligible compared with the staff time saved by avoiding manual inbox triage, drafting routine replies, and chasing urgent issues that would otherwise sit unread.

## 5. Risks & Guardrails

- **Sensitive tenant/lease data leakage** → **Enforce role-based access before retrieval:** the assistant may search and quote only the policy docs, property records, and lease files that the logged-in staff member is already permitted to view; maintenance coordinators can see only their assigned buildings, while finance- or legal-only lease clauses stay blocked unless the user has that permission. Redact tenant names, unit numbers, and addresses in logs, analytics, and model-training exports by default.

- **Wrong or invented maintenance answers** → **Require grounding in approved documents plus an honesty floor:** every tenant reply must be based on the company’s maintenance policies, lease terms, vendor procedures, or emergency playbooks, with the source shown to staff before send. If the system cannot find clear support—for example on liability, rent credits, or after-hours obligations—it must say it is unsure and route to a human instead of guessing.

- **Irreversible or high-impact actions taken automatically** → **Keep the system read-only unless a human approval gate is passed:** the AI may draft replies, classify urgency, and prepare work-order recommendations, but it cannot send contractor instructions, promise reimbursements, amend lease interpretations, close tickets, or notify emergency services without staff approval. “Urgent” items such as no heat, flooding, fire, gas smell, or lockout should be escalated to the on-call manager within the hour, but final outbound action remains human-approved.

- **Cost runaway from daily email volume and document search** → **Set budgets and metering tied to the 60-emails/day workflow:** cap model spend per day/month, track cost per triaged email, and alert management if retrieval or response costs spike above target. Use smaller/cheaper models for classification and urgency detection, reserve larger models for complex lease/policy lookups, and throttle repeated searches across the same property documents to avoid paying multiple times for identical retrieval.

## 6. 30-Day Roadmap

**30-Day Roadmap**

- **Week 1 (smallest useful slice, live):** Launch a single shared inbox workflow for **maintenance emails only** that uses approved policy/FAQ documents to **draft replies for review** and **flags obvious urgent cases** (e.g., no heat, major leak, lockout) to the on-call property manager within the hour; keep scope to one property portfolio so **one person can ship it**.
- **Week 2 (measure against the success metric):** Track **time-to-first-response, % of urgent emails escalated within 1 hour, % of emails triaged same business day, and manager edit/approval rate** on drafted replies, then review a sample for accuracy, privacy handling, and missed urgencies.
- **Weeks 3–4 (widen or fix):** If metrics are met, expand to all maintenance inboxes and add more policy/lease-backed answer categories; if not, tighten urgency rules, improve document retrieval, add human-review checkpoints, and resolve any confidentiality or access-control gaps before broader rollout.

---

## Attestation

| | |
|---|---|
| Author | _your name_ |
| Pair reviewer | _their name — reviews for: metric is measurable · guardrails are specific · week-1 slice is real_ |
| Reviewed on | _date_ |
