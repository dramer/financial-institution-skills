---
name: fl-unclaimed-property
description: Florida only. Works out dormancy, owner notice and reporting dates for inactive accounts, official checks and safe deposit boxes under chapter 717, Florida Statutes, and reviews code that tracks inactivity. Use when staff or developers ask about unclaimed or abandoned property, escheat, dormant accounts, due diligence letters or the yearly report to the Department of Financial Services.
license: Apache-2.0
---

# Florida unclaimed property

Prepare dates, checks and draft letters for operations and compliance staff. **Never mark property as abandoned, close an account, charge a fee, send a letter or file a report.**

The law changed in 2026 (chapter 2026-174) and now says "abandoned property". Older guides, vendor settings and letter templates may be out of date.

## 1. Gather the facts

Ask only for what is missing, and never for names, Social Security numbers or account numbers:

- The type of property and its value
- The date the clock starts. See the table in [references/fl-chapter-717.md](references/fl-chapter-717.md)
- The owner's last activity of any kind, **including on other accounts at the same institution**
- The state of the owner's last known address. If it is not Florida, stop and send the question to counsel, because another state's law probably applies
- Whether the institution knows that the owner has died, and the date
- Whether mail has come back, and whether the owner chose email
- The date the institution plans to file

Securities, retirement accounts, trusts, gift cards and payroll have their own rules. This skill does not cover them.

## 2. Check for owner activity

Read the reference. List each contact, and whether the record shows it. Activity that was set up in advance, such as automatic deposits, does not count on its own. If a record is unclear, ask staff to check it. Do not assume either way.

## 3. Work out the dates

```bash
python3 scripts/property_dates.py --type deposit --start 2022-03-15 --value 1500
```

- `--type`: `deposit`, `official-check`, `money-order`, `travelers-check`, `safe-deposit`, `virtual-currency` or `other`
- `--owner-died`: the date of death, if the institution knows of it
- `--filing`: the planned filing date. It defaults to April 30, the last day before May 1

Notice dates count back from the **real filing date**. If the plan changes, run the script again.

## 4. Review code, if asked

Check that the system:

- Tells owner activity apart from automatic transactions, interest and fees
- Looks across all of the owner's accounts
- Saves what the activity was, when it happened and where the proof is
- Handles time deposits that renew automatically from the first maturity, or the last renewal that the owner agreed to
- Stores dormancy periods and dollar limits as dated settings, not fixed numbers
- Stops the process when an owner responds, and keeps the proof
- Keeps Social Security numbers out of logs and letters

Show the file and line for each gap.

## 5. Deliver

1. Missed or nearest dates, first
2. A table: property type, clock start, presumed abandoned, notice dates, report due
3. Owner activity found, and gaps in the record
4. Draft letters, if asked, with the content the reference lists and blanks for facts
5. Questions for counsel

Mark the work "Draft for compliance review".
