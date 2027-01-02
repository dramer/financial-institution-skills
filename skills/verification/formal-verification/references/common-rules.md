# Common rules in any software, and what to ask

These are starting points, not policy. The people who own the business rule decide the exact wording, exceptions and limits. If the software handles money, loans or payments, also read [banking-rules.md](banking-rules.md).

| Rule | Examples | Ask the owner | Where it usually breaks |
|---|---|---|---|
| Nothing appears or disappears | Stock moved between warehouses, credits moved between plans, seats moved between flights | What may add or remove units? Who corrects a wrong count? | A failure between the two updates, an adjustment that is not recorded |
| One effect for each request | One order, booking, email or refill for each request, however often it is sent | How long is a repeat recognized? What if the details change? | Looking for the request ID before saving it, a client that makes a new ID for each retry, a message delivered twice |
| All or nothing | An order without its stock reservation, an account without its owner | If two systems are involved, who repairs a half-finished change, and how soon? | Separate commits, messages sent before the commit |
| A limit holds under load | The last ticket is sold once, a room has one booking at a time, a plan allows 5 users | Is going over ever allowed, such as planned overbooking? Do pending items count? | Counting first and saving later, without a lock or a database constraint |
| Each customer sees only their own data | One company never reads another company's files, one patient never opens another's record | Who may cross the line, such as support staff, and is it recorded? | A lookup by ID without the customer check, shared caches, exports, search and background jobs |
| Permission | Only the author publishes, only a clinician signs | Who may act for someone else? What happens when access is removed midway? | A check on the screen but not in the service |
| Two different people | The person who wrote a change cannot also approve it | Do two accounts of one person count as two? Does an edit cancel the approval? | Comparing roles instead of people, edits after approval |
| Valid state changes | A cancelled order never ships, a closed case is not edited | Can it be reopened, by whom, and what is checked again? | A second path that writes the state directly, a late action on an item that has already moved on |
| What was reviewed is what happens | The build that was tested is the one that is released | Which changes need a new review? | Comparing some fields and not others, a long wait between review and action |
| Unknown is not success | No reply from a supplier, sensor or service is never treated as done or as failed | Who may act while the result is unknown? What is the safe choice? | A timeout treated as a failure and retried, an empty list of checks counting as "all passed" |
| Deleted means deleted | A removed user disappears from copies, search and exports too | What must be kept, for how long, and why? | Caches, backups and other systems that nobody listed, a late job that writes the record again |
| History is never rewritten | An audit entry is added for every change, and never edited | Which actions need an entry? Who may read it? | A change saved without its entry, a bulk fix made directly in the database |
| Amounts and units stay exact | A dose, weight, price or quota keeps its unit and its approved rounding | Which unit, and which rounding at which step? | Mixed units, floating-point values, rounding each line and then the total |
| Time order | Nothing ends before it starts, and access stops when it expires | Which time zone? Is the last moment included? | Time zones, month ends, daylight saving changes, clocks that disagree |

Software that controls equipment, or that affects treatment or safety, has its own standards and qualified reviewers. This skill can find mistakes there, but it does not replace that process. Say so.

## Turning a rule into a property

Write it so that a program can say yes or no.

- Weak: "Orders are safe to retry."
- Better: "For every request ID, at most one order is saved, also when requests with that ID overlap."

Then name one case that breaks it. If nobody can think of one, the rule is probably too vague.
