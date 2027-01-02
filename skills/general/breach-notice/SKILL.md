---
name: breach-notice
description: Works out who must be told about a breach of personal information, by when and with what content, under the laws of California, Florida, Illinois, New York and Texas, and how federal banking rules fit in. Use when a company asks about data breach notice, a notice deadline, notice to an attorney general or other state agency, or a vendor breach.
license: Apache-2.0
---

# Breach notice

Prepare a notice plan for legal and privacy staff. **Never decide that an event is or is not a reportable breach, and never send a notice.**

**States covered:** California, Florida, Illinois, New York and Texas. The law that applies depends on where the affected people live, not where the company is. If people live anywhere else, name those places at the top of the plan as **not covered, needs counsel**. Every state has its own law. Never apply one state's rules to another.

Ask for counts and kinds of data, not for anyone's personal information. Suggest that the user ask counsel how to keep the work privileged before writing detailed findings.

## 1. Gather the facts

Ask only for what is missing:

- The first date that anyone discovered the breach, was told of it or had reason to believe it happened
- The date a breach was determined, if that was later. Do not choose the later date to gain time. If a date is disputed, show both and ask counsel
- The number of people affected, by state or country of residence
- The kinds of data, whether they were encrypted, and whether the key was taken too
- Whether the data was taken, or only seen. Some states cover access alone
- Whether the event was at the organization or at a vendor, and when the vendor gave notice
- Whether law enforcement has asked for a delay, and whether that is in writing
- The organization's federal regulator, and any state charter or license
- Notices already sent, with dates

## 2. Check each state's law

Read only the pages for the states involved:

[California](references/california.md) · [Florida](references/florida.md) · [Illinois](references/illinois.md) · [New York](references/new-york.md) · [Texas](references/texas.md)

For each state, compare the data with its definition of personal information. List what matches, what does not and what is unclear. Send unclear points to counsel.

## 3. Work out the dates

```bash
python3 scripts/notice_dates.py --discovered 2027-03-01 --people CA=1200 --people TX=300
```

- `--determined`: the date a breach was determined, if later. Only Texas counts from it
- `--fl-good-cause`: only if written good cause was given to Florida within its first 30 days

The dates are outer limits, not targets. Every one of these laws also says to act without unreasonable delay. When several states are involved, suggest one schedule that meets the earliest date.

## 4. Fit in the other rules

- **Federal regulator notice** is separate and much faster: 36 hours for a bank's notification incident, and 72 hours for a federally insured credit union's reportable cyber incident. See [federal rules](references/federal.md).
- **State financial regulators** may need notice too. The New York, Texas and California pages say when.
- **Federal notice to customers** may count under some state laws, and not under others. Check each state page. It rarely replaces notice to the state's agencies.

Do not assume that the federal route covers everyone, such as employees or people who are not customers. Ask counsel to confirm.

## 5. Deliver

1. Overdue or nearest deadlines, and places this skill does not cover, first
2. A table: state, who must be told, latest date, rule, owner, status
3. Required content for each notice, with blanks for missing facts
4. Exceptions that might apply, and the evidence each one needs
5. Questions for counsel

If asked for a draft notice, use plain words, say what happened and what people can do, and do not play down the risk. Use the headings that California requires if anyone there is affected. Leave the number of Illinois residents out of a notice to people in Illinois. Mark it "Draft for legal review".
