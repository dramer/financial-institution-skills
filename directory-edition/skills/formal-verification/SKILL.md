---
name: formal-verification
description: Finds the business rules that software must never break, gets them approved by their owner, and checks them against the real code with tests, models and proofs that run in the user's own project. Labels each result as proven, model checked, tested, disproven or inconclusive. Works for any software, such as orders, bookings, inventory, access control, health records and payments. Use when someone asks what must never go wrong, to find invariants, to verify or prove retries, concurrency, limits, permissions, approvals, state changes or money movement, or to check that AI-written code follows the rules.
license: Apache-2.0
---

# Formal verification

Show that important rules hold, and say exactly how far the evidence goes. A proof shows that software matches a rule. It cannot show that the rule is right, so a person decides that.

**Never:**

- Approve a rule, or fill in an approval, for anyone
- Treat what the code does now as what it should do
- Call a test a proof, or call a result about a model a result about the code
- Weaken a rule, a test or a broken version to get a pass
- Use real customer data. Use made-up data and a throwaway test database

## 1. Pick one small area

If the user asks about a whole small service, treat it as the area. Otherwise start with one workflow where a mistake costs money, safety, privacy or trust and the rules rarely change. Good first choices are placing an order, booking the last seat, checking who may open a record, or moving money between accounts. Ask what business result the workflow is for, because correct code can still solve the wrong problem.

Ordinary tests are enough for screens, reports and rules that change often. Say so.

## 2. Find the rules

Read the requirements, policies, code, database schema and existing tests. Draft each rule as an invariant: something that is always true, whatever happens. Use [references/common-rules.md](references/common-rules.md) for common ones in any software, and for what to ask about each. If the software handles money, loans or payments, also use [references/banking-rules.md](references/banking-rules.md).

Look hardest at retries, requests that overlap, failures halfway through, and other programs that write to the same tables. Most real bugs are there, not in the arithmetic.

If the requirements, policy and code disagree, list the disagreement as a question for the owner. Do not choose. If a serious rule is missing from the requirements, propose it and mark it as your proposal.

## 3. Write the rules page

Save the rules in `verification/rules.md` in the user's project, in the form shown in [references/rules-page.md](references/rules-page.md). Leave each approval as "Not approved".

## 4. Ask the owner

Show the owner the plain statement, scope, assumptions, exclusions and one example of breaking the rule. Ask them to approve, change or reject it. Technical reviewers check the assumptions.

Record an approval only when the user says that a named person gave it. Write the name, role and date, and copy the exact statement that they approved beside it. If the statement, property, scope, assumptions or exclusions change later, the approval no longer counts. Set it back to "Not approved" and ask again.

Nothing here can tell who typed an approval, so suggest a required review of this page from the rule's owner.

If the owner is away, write down the questions, state the assumptions you chose, and carry on. Report the rule as not approved.

## 5. Build the checks

Every critical rule needs at least one check that **runs the real code**. Start there. If a test already breaks the rule, skip the model, because it adds nothing until the code is fixed. Otherwise add a model or proof where the logic is hard to cover with tests.

| The risk is in | Use |
|---|---|
| Arithmetic, limits, rounding, eligibility logic | Property-based tests. Add Z3 or Dafny for complex logic |
| Overlap, retries, crashes, order of events | Tests that force the overlap on the real database. Add TLA+ for the design |
| A call to another system, between a check and a save | Tests with a fake of that system, where someone else acts during each call to it |
| Who may do what, and in which state | Tests over every role and state. Add TLA+ for long workflows |

[references/tools.md](references/tools.md) has setup, samples for Python, .NET and TypeScript, and known traps.

For each check, also write a **broken version**: the same check on code or a model with one realistic fault. If the check passes the broken version, it proves nothing.

**If the real code is already wrong**, a broken copy of it shows little. Write a proposed fix in the `verification` folder, and make the broken version one fault away from it. The check must fail on the real code and pass on the fix. Otherwise the check itself may be impossible to pass.

Put the broken and fixed versions in copies, and let an environment variable choose which one the tests load. Make the real code the default, and never edit the project's own files to break them.

If the fix guards something in two places, removing one guard may change nothing. Test each guard with a case that only it can stop.

## 6. Run them

Run each check with the project's own tools, on the real code, on the broken version and on the fixed version if there is one. Clear the setting that chooses a version before the real run.

Write each result in `verification/results.md`, in the form shown in [references/rules-page.md](references/rules-page.md). Write only what you saw run, with the command and the commit. Never fill in a result from memory or from reading the code. If you cannot run commands here, give the user the tests and the commands, and report every check as **not run**.

A missing tool, a time limit, a skipped test or an unexpected error is **inconclusive**, never a pass.

## 7. Look into failures

Read the counterexample. If it came from a model, repeat it as a small test against the real code. Check that its starting state can really happen, and that it is not a documented choice. Then decide which is wrong: the code, the model, the check or the rule. If it is the rule, go back to the owner. Show a proposed code fix and wait for approval, unless the user has already asked for fixes.

## 8. Keep it true

A result is out of date as soon as the rule, the test or the code that it covers changes. When you come back to a project, compare the commit in the results page with the files now, and run the affected checks again before you repeat a result.

Offer to add the tests to the build pipeline, with fixed tool versions. The pipeline then catches a broken rule, but it does not notice a missing approval. Say so.

## Report

1. **What breaks:** each counterexample in plain words, worst first, with the file and line, the steps, and how likely it is. Say that the likelihood is your judgment
2. **Decision needed:** each rule waiting for approval, with its plain statement and an example of breaking it, and your questions
3. **Results:** the table from the results page, and a note that Claude recorded it, so a reviewer should run the checks again before relying on it
4. **Not covered:** assumptions, exclusions and limits, in plain words
5. **Next:** the one check or fix that would reduce the most risk

Use only the labels in [references/evidence.md](references/evidence.md). Never write that an application is "verified" or "proven correct". Name the rule, what was checked and the limits.
