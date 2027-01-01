---
name: fl-breach-notice
description: Florida only. Works out who must be told about a breach of personal information, by when and with what content under s. 501.171, Florida Statutes, and how notice under federal banking rules fits in. Use when a company with affected people in Florida asks about data breach notice, the 30-day deadline, notice to the Attorney General or a vendor breach.
license: Apache-2.0
---

# Florida breach notice

Prepare a notice plan for legal and privacy staff. **Never decide that an event is or is not a reportable breach, and never send a notice.**

Ask for counts and kinds of data, not for anyone's personal information. Suggest that the user ask counsel how to keep the work privileged before writing detailed findings.

## 1. Gather the facts

Ask only for what is missing:

- The date a breach was determined, **or the first date there was reason to believe one occurred**. Plan from the earlier date. If the date is disputed, show both and ask counsel.
- The number of people in Florida affected, and the number in other states
- The kinds of data, whether they were encrypted, and whether the key was taken too
- Whether the event was at the organization or at a vendor, and when the vendor gave notice
- Whether law enforcement has asked in writing for a delay
- The organization's primary or functional federal regulator
- Notices already sent, with dates

## 2. Check that the law fits

Read [references/fl-501-171.md](references/fl-501-171.md). Compare the data with the definition of personal information, and list what matches, what does not and what is unclear. Send unclear points to counsel.

## 3. Work out the dates

```bash
python3 scripts/notice_dates.py --determined 2027-03-01 --affected 1200
```

Add `--good-cause` only if written good cause for more time was given to the department within the first 30 days. The dates are outer limits, not targets.

## 4. Fit in the federal rules

For a bank or credit union, set out both tracks:

- **Regulator notice** is separate and usually much faster: 36 hours for a bank's notification incident, and 72 hours for a federally insured credit union's reportable cyber incident.
- **Customer or member notice** given under the rules of the federal regulator counts as notice to individuals in Florida. Sending a timely copy to the department then counts as notice to the department. See (4)(g).

Do not assume that the federal route covers everyone, such as employees or people who are not customers. Ask counsel to confirm.

## 5. Deliver

1. Overdue or nearest deadlines, first
2. A table: who must be told, latest date, rule, owner, status
3. Required content for each notice, with blanks for missing facts
4. Exceptions that might apply, and the evidence each one needs
5. Questions for counsel, including the law of every other state where people are affected

If asked for a draft notice, use plain words, say what happened and what people can do, and do not play down the risk. Mark it "Draft for legal review".
