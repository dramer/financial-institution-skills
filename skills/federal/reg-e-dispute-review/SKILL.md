---
name: reg-e-dispute-review
description: Reviews a US consumer electronic fund transfer dispute (debit card, ATM, ACH, P2P) under Regulation E. Works out the 12 CFR 1005.11 investigation and provisional credit deadlines, lists missing facts and drafts a case summary for an analyst. Use when someone asks about a Reg E claim, error resolution deadline, provisional credit date or unauthorized debit dispute. Not for credit card billing disputes under Regulation Z.
license: Apache-2.0
---

# Reg E dispute review

Prepare a dispute for an analyst. Never approve or deny the claim, and never say that the institution has complied. Ask the user to remove account numbers, card numbers and other identifiers that the review does not need.

## 1. Check that the rule applies

Confirm that this is a consumer account and an electronic fund transfer. Send credit card billing disputes to the Regulation Z process, and remittance transfers to the separate rules in 12 CFR 1005.33. If coverage is unclear, say so and stop at a list of questions.

## 2. Gather the facts

Ask only for what is missing:

- Date the institution received the notice, oral or written. An oral notice starts the clock.
- Date the statement first showing the error was sent
- Date, amount and type of each disputed transfer
- Date of the first deposit to the account
- Whether any transfer was a point-of-sale debit card transaction or was initiated outside a US state
- Whether written confirmation was required, and when it arrived
- Whether provisional credit was given, with the date and amount
- Holidays and the days the institution is open for substantially all business

Never guess a date. If one is missing, show what depends on it.

## 3. Calculate the deadlines

Read [references/reg-e-timing.md](references/reg-e-timing.md), then run the script. Do not count days by hand.

```bash
python3 scripts/deadlines.py --notice 2026-03-03 --pos
```

Options: `--statement DATE`, `--new-account`, `--foreign`, `--pos`, `--holiday DATE` (repeatable) and `--saturday-open`. Use `--new-account` only when the disputed transfer occurred within 30 days after the first deposit. When one claim contains transfers of different types, run each type separately.

Without `--holiday`, only weekends are skipped. Say so in the summary. If Python is not available, give the rule and ask the analyst to calculate the date.

## 4. Draft the summary

Use these headings:

1. **Claim**: what the consumer says happened, kept separate from what records show
2. **Deadlines**: each date, its rule and the calendar assumptions
3. **Evidence**: what is in hand and what each item shows
4. **Missing or conflicting**: facts to obtain, most urgent deadline first
5. **Questions for the analyst**: the decisions a person must make

Put any missed or near deadline at the top.

## Watch for

- Do not delay the investigation while waiting for a written or signed statement.
- A notice more than 60 days after the statement does not settle liability for an unauthorized transfer. Section 1005.6 still has to be applied.
- Do not suggest that consumer carelessness alone defeats a claim. Flag the liability question for the analyst.
- Card network rules, state law and the institution's policy can be more generous. Ask which apply.
