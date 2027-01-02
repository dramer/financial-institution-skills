# The rules page and the results page

Keep two pages in the user's `verification` folder. The made-up example shows the form.

## rules.md

> **ORD-001 One order for each request**
> Criticality: critical
> Statement: Sending the same order request again never creates a second order.
> Property: For every request ID, at most one row in `orders` has that ID, also when requests with that ID overlap.
> Scope: orders placed through the web shop
> Assumptions: the client sends the same ID when it retries
> Exclusions: orders typed in by staff
> Source: Proposed, not in the requirements
> Owner: Product owner, to be named
> Approval: Not approved
> Checks: "overlap", a test on the real code

- **Criticality** is critical or normal. A critical rule needs at least one check on the real code.
- **Statement** is one plain sentence for the owner. **Property** is the exact version that a program can check.
- **Source** is the document and section. If you suggested the rule, say so.
- **Approval**, once given: "Approved by NAME, ROLE, DATE", followed by the exact statement they approved.

## results.md

| Rule and check | Method | Ran on | Command | Commit and date | Real code | Broken version | Fixed version | Label | Does not cover |
|---|---|---|---|---|---|---|---|---|---|
| ORD-001 overlap | Test | Real code | The exact command | Commit, and "with uncommitted changes" if so | No failure in 200 rounds | Caught | None | Tested | Other programs that write orders |

- Use the labels in [evidence.md](evidence.md).
- For a failure, add the counterexample below the table in plain steps.
- Keep earlier results, and mark them **Out of date** when the code has changed.
- Split a rule into several checks when it can break in separate ways. One check stops at its first failure.
