# Common rules, and what to ask

These are starting points, not policy. The institution's own owners decide the exact rule, exceptions and limits.

| Rule | Plain statement | Ask the owner | Where it usually breaks |
|---|---|---|---|
| Conservation | A transfer never creates or loses money | Are there fees, holds, or more than one currency? Which accounts count? | A failure between debit and credit, fees taken but not recorded |
| One posting for each request | Sending a request again never posts twice | How long is a key kept? What if the details change? Does a refused request use up its key? | Looking for the key before saving it, a client that makes a new key for each retry |
| All or nothing | A failed transfer leaves no partial result | If two systems are involved, who repairs a half-finished one, and how soon? | Separate commits, messages sent before the commit |
| Balance limit | Overlapping requests cannot pass the limit | Ledger or available balance? Do holds and overdraft count? | Reading the balance without a lock |
| Total over time | At most a set amount leaves in a day | Which day counts, requested or paid? Which time zone? Do pending items count? | Checking when requested but not when approved later, overlapping requests |
| Positive amounts | Every amount is above zero | Are refunds and corrections separate operations? | A negative payment that adds money or frees up a limit |
| Exact amounts | Amounts and rounding follow the approved rule | Which rounding, at which step? Where does the leftover cent go? | Floating-point amounts, rounding each line and then the total |
| Permission | Only an allowed person or program may do this | Who may act for someone else? What happens when access is removed midway? | A check on the screen but not in the service |
| Two-person approval | One person cannot fill both roles | Do two accounts of one person count as two? Can a person approve a change that they edited? | Comparing roles instead of people, edits after approval |
| Valid state changes | A rejected loan cannot be funded | Can it be reopened, by whom, and what is checked again? | A second path that writes the state directly, a late action on an item that has already moved on |
| What was reviewed is what is sent | The facts that a person or a rule approved are still true when the action happens | Which changes need a new review: amount, terms, documents? | Comparing some fields and not others, a long wait between review and action |
| Outside systems | A reply of "later" or no reply is never treated as done or as failed | Who may act while the result is unknown? Who undoes it? | A return or cancel accepted while an earlier request can still apply |
| Automatic decisions | Nothing is approved automatically unless every check ran and passed | Does a missing or unreadable document count as a fail? What if a rule is switched off? | An empty list of checks counting as "all passed", a setting that changes midway |
| Date order | Nothing expires before it starts | Which time zone and business calendar? Is the last day included? | Time zones, month ends, daylight saving changes |

## Turning a rule into a property

Write it so that a program can say yes or no.

- Weak: "Transfers are safe to retry."
- Better: "For every key, at most one debit and one credit are saved, also when requests with that key overlap."

Then name one case that breaks it. If nobody can think of one, the rule is probably too vague.
