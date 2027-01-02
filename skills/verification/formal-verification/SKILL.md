---
name: formal-verification
description: Finds the business rules that software must never break, gets them approved by their owner, and checks them with proofs, model checking and tests against the real code. Labels each result as proven, model checked, tested, disproven or inconclusive. Works for any software, such as orders, bookings, inventory, access control, health records and payments. Use when someone asks what must never go wrong, to find invariants, to verify or prove retries, concurrency, limits, permissions, approvals, state changes or money movement, or to check that AI-written code follows the rules.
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

## 3. Write the registry

Save the rules in `verification/registry.json` in the user's project. The fields are in [references/registry.md](references/registry.md). Leave `approval` as `null`.

## 4. Ask the owner

Show the owner the plain statement, scope, assumptions, exclusions and one example of breaking the rule. Ask them to approve, change or reject it. Technical reviewers check the assumptions.

Once a person has approved it, they record the approval, or tell you to, with the value from the command below. Run every command here from the user's project, with the project's own Python, such as `.venv/bin/python`. Replace `SKILL` with the full path of this skill's folder.

```bash
python3 SKILL/scripts/verify.py digest verification/registry.json
```

```json
"approval": {"by": "Name", "role": "Product owner", "date": "2027-01-15", "digest": "..."}
```

If the meaning of the rule changes later, the approval stops counting. The script cannot tell who typed it, so protect the registry with a required review from the rule's owner.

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

For each check, also write a **broken version**: the same check on code or a model with one realistic fault. If the check passes the broken version, it proves nothing. The registry calls this `control`.

**If the real code is already wrong**, a broken copy of it shows little. Write a proposed fix in the `verification` folder, register it as `reference`, and make the broken version one fault away from it. The check must fail on the real code and pass on the fix. Otherwise the check itself may be impossible to pass. For Python, [assets/code_variants.py](assets/code_variants.py) switches between these versions without touching the project's files.

If the fix guards something in two places, removing one guard may change nothing. Test each guard with a case that only it can stop.

## 6. Run them

Read the commands in the registry first, because this starts them:

```bash
python3 SKILL/scripts/verify.py run verification/registry.json
```

Only these receipts count as results. Never edit `receipts.json` or report a result that you did not see run. If you learn something useful another way, report it separately as "seen once, not in the saved results". A missing tool, a time limit or an unexpected error is **inconclusive**, never a pass.

## 7. Look into failures

Read the counterexample. If it came from a model, repeat it as a small test against the real code. Check that its starting state can really happen, and that it is not a documented choice. Then decide which is wrong: the code, the model, the check or the rule. If it is the rule, go back to the owner. Show a proposed code fix and wait for approval, unless the user has already asked for fixes.

## 8. Keep it true

```bash
python3 SKILL/scripts/verify.py check verification/registry.json
```

This fails when a critical rule is not approved, has a failed, missing or inconclusive check, or has nothing that covers the real code. It also fails when a listed file has changed since the last run, so list every file that the rule depends on. Offer to add `run` to the build pipeline, with fixed tool versions.

## Report

1. **What breaks:** each counterexample in plain words, worst first, with the file and line, the steps, and how likely it is. Say that the likelihood is your judgment
2. **Decision needed:** each rule waiting for approval, with its plain statement and an example of breaking it, and your questions
3. **Results:** the table from the script
4. **Not covered:** assumptions, exclusions and limits, in plain words
5. **Next:** the one check or fix that would reduce the most risk

Use only the labels in [references/evidence.md](references/evidence.md). Never write that an application is "verified" or "proven correct". Name the rule, what was checked and the limits.

## Worked example

[examples/internal-transfer](examples/internal-transfer/README.md) comes from banking, but the method is the same for any software. It checks three rules for a transfer between accounts, with real code, a real database, a proof, a concurrency model and three broken versions.
