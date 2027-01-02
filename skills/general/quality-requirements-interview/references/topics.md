# Interview topics

Use these as prompts. Adapt the wording to the system, and skip what has been answered.

| Topic | Find out | A testable result names |
|---|---|---|
| Availability | When people need it, what they do when it is down, when maintenance is acceptable | Hours of service, percentage and measuring period |
| Recovery | How long the business can wait, and how much recent work it can re-enter | Recovery time, recovery point, how often recovery is tested |
| Performance | Busiest day and hour, largest file or batch, steps where waiting causes harm | Response time at a percentile under a stated load |
| Correctness | Which amounts, dates or decisions must never be wrong, and how errors are found | Rounding rule, reconciliation check, tolerance |
| Access | Who may view, change and approve, and which actions need two people | Role, action, expected refusal |
| Privacy | Which fields are needed, who sees them in full, where copies go | Masking rule, allowed fields, test data rule |
| Protection | How people prove who they are, which connections leave the organization | Sign-in method, encryption in transit and at rest |
| Audit trail | Which events someone must be able to reconstruct later, and who reviews them | Event, recorded fields, protection from change |
| Retention | How long each kind of record is kept, and what stops deletion | Period, starting event, legal hold, proof of deletion |
| Accessibility | Devices, assistive technology, languages, paper or phone alternatives | WCAG version and level, tasks tested |
| Integrations | What each connected system promises, and what happens when it fails or sends a duplicate | Timeout, retry, duplicate handling, message shown |
| Vendors | Which outside companies run or see part of it, and how the organization could leave | Service level, notice period, data return |
| Operations | Who is alerted, who can fix it, how a bad release is undone | Alert condition, response time, rollback time |
| AI features | What the model may see and decide, and who checks it | Allowed data, human approval step, fallback |
