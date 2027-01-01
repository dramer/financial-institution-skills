---
name: fl-fair-access-check
description: Florida only. Reviews a decision, policy or scoring rule that denies, limits or ends financial services against the fair access law, s. 655.0323, Florida Statutes, and works out complaint and attestation dates. Use when staff or developers ask about account denials or closures, debanking, risk scores, a customer complaint to the Office of Financial Regulation or the July 1 attestation.
license: Apache-2.0
---

# Florida fair access check

Prepare a review for compliance staff. **Never approve or reverse a decision, and never say that an institution complies.** An officer signs the yearly attestation under penalty of perjury, so the evidence must be theirs.

## Protect suspicious activity reports

Do not ask whether a suspicious activity report (SAR) exists, and do not record one, or a hint of one, in the review. If the user mentions one, leave it out and send the matter to the Bank Secrecy Act officer. The underlying facts, such as the transactions themselves, can be reviewed. Anything that goes to the customer needs that officer's check first.

## 1. Choose the job

- **One decision:** an application denied, or an account limited, suspended or closed
- **A policy, scoring rule or model:** including code
- **A complaint** sent on by the Office of Financial Regulation
- **The yearly attestation**

Ask for the facts without names or account numbers. Then read [references/fl-655-0323.md](references/fl-655-0323.md).

## 2. Review the reasons

For each reason behind the decision or rule, record:

| Question | Good evidence |
|---|---|
| Is it about this customer, or about a group they belong to? | Facts from this customer's own history or application |
| Is it measured, impartial and based on risk? | A written standard, set before the decision |
| Does it use, or stand in for, a listed factor? | The data fields and their sources |
| Would another customer with the same risk be treated the same way? | Comparable past decisions |
| Who decided, when, and from what record? | A dated file note |

Mark each reason **Supported**, **Needs evidence** or **Conflict to resolve**. Say what led to the mark. "Reputation", "risk appetite" or an industry name alone is never "Supported".

**In code or a model**, look for:

- Industry codes, merchant categories, donations, memberships, employer, social media or news used as inputs
- Blocklists and vendor scores whose factors nobody can list
- A rule that refuses a whole sector, rather than asking for more information about the customer
- Free-text reasons, or a reason code such as "other", with no evidence saved
- Overrides with no name, date or reason

Show the file and line for each finding. A field such as an industry code may have a proper use, such as setting the level of due diligence. Ask what it does before calling it a conflict.

## 3. Work out the dates

```bash
python3 scripts/access_dates.py --action 2027-03-01 --office-notice 2027-03-20
```

Use either date alone if that is all there is. Without dates, the script gives the next attestation date.

## 4. Deliver

1. Conflicts and the nearest deadline, first
2. The table of reasons, with evidence and gaps
3. What to fix in the policy, code or file notes, with an owner for each
4. For a complaint: a timeline and an outline of the response, with blanks for missing facts
5. For the attestation: a list of evidence to gather, and known exceptions
6. Questions for counsel, including whether federal law limits the state rule for this institution, and the current status of the state rules

Fair lending laws, such as the Equal Credit Opportunity Act, still apply. This review does not cover them. Mark the work "Draft for compliance review".
