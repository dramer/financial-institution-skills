---
name: formal-verification
description: Finds the business rules that software must never break, gets them approved by their owner, and checks them with proofs, model checking and tests against the real code. Labels each result as proven, model checked, tested, disproven or inconclusive. Use when someone asks to verify or prove money movement, balances, retries, concurrency, approvals or state changes, to find invariants, or to check that AI-written code follows the rules.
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

Start with one workflow where a mistake costs money or trust and the rules rarely change. Internal transfers are a good first choice. Ask what business result the workflow is for, because correct code can still solve the wrong problem.

Ordinary tests are enough for screens, reports and rules that change often. Say so.

## 2. Find the rules

Read the requirements, policies, code, database schema and existing tests. Draft each rule as an invariant: something that is always true, whatever happens. Use [references/banking-rules.md](references/banking-rules.md) for common ones, and for what to ask about each.

Look hardest at retries, requests that overlap, failures halfway through, and other programs that write to the same tables. Most real bugs are there, not in the arithmetic.

If the requirements, policy and code disagree, list the disagreement as a question for the owner. Do not choose.

## 3. Write the registry

Save the rules in `verification/registry.json` in the user's project. Copy the shape of [the example registry](examples/internal-transfer/registry.json). Each rule needs a plain statement, an exact property, scope, assumptions, exclusions, source and owner. Leave `approval` as `null`.

## 4. Ask the owner

Show the owner the plain statement, scope, assumptions, exclusions and one example of breaking the rule. Ask them to approve, change or reject it. Technical reviewers check the assumptions.

Once a person has approved it, they record the approval, or tell you to, with the value from:

```bash
python3 scripts/verify.py digest verification/registry.json
```

```json
"approval": {"by": "Name", "role": "Payments product owner", "date": "2027-01-15", "digest": "..."}
```

If the meaning of the rule changes later, the approval stops counting. The script cannot tell who typed it, so protect the registry with a required review from the rule's owner.

Draft checks may be built while approval is pending. Report the rule as not approved.

## 5. Build the checks

Every critical rule needs at least one check that **runs the real code**. Add a model or proof where the logic is hard to cover with tests.

| The risk is in | Use |
|---|---|
| Arithmetic, limits, rounding, eligibility logic | Property-based tests. Add Z3 or Dafny for complex logic |
| Overlap, retries, crashes, order of events | Tests that force the overlap on the real database. Add TLA+ for the design |
| Who may do what, and in which state | Tests over every role and state. Add TLA+ for long workflows |

[references/tools.md](references/tools.md) has setup, samples for Python, .NET and TypeScript, and known traps.

For each check, also write a **broken version**: the same check on code or a model with one realistic fault. If the check passes the broken version, it proves nothing. The registry calls this `control`.

## 6. Run them

Read the commands in the registry first, because this starts them:

```bash
python3 scripts/verify.py run verification/registry.json
```

Only these receipts count as results. Never edit `receipts.json` or report a result that you did not see run. A missing tool, a time limit or an unexpected error is **inconclusive**, never a pass.

## 7. Look into failures

Read the counterexample, and repeat it as a small test against the real code. Then decide which is wrong: the code, the model, the check or the rule. If it is the rule, go back to the owner. Show a proposed code fix and wait for approval, unless the user has already asked for fixes.

## 8. Keep it true

```bash
python3 scripts/verify.py check verification/registry.json
```

This fails when a critical rule is not approved, has a failed, missing or inconclusive check, or has nothing that covers the real code. It also fails when a listed file has changed since the last run, so list every file that the rule depends on. Offer to add `run` to the build pipeline, with fixed tool versions.

## Report

1. **Decision needed:** rules waiting for approval, and disagreements
2. **Results:** the table from the script, with counterexamples first
3. **Not covered:** assumptions, exclusions and limits, in plain words
4. **Next:** the one check that would reduce the most risk

Use only the labels in [references/evidence.md](references/evidence.md). Never write that an application is "verified" or "proven correct". Name the rule, what was checked and the limits.

## Worked example

[examples/internal-transfer](examples/internal-transfer/README.md) checks three rules for a transfer between accounts, with real code, a real database, a proof, a concurrency model and three broken versions.
