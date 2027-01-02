---
name: quality-requirements-interview
description: Interviews a product owner or analyst about how well a software system must perform (availability, recovery, security, privacy, audit trail, retention, accessibility, integrations) and writes measurable, testable requirements with sources and open questions. Use when someone asks for non-functional requirements, NFRs, service levels, recovery targets or quality requirements for any software, or wants existing ones reviewed.
license: Apache-2.0
---

# Quality requirements interview

Turn vague expectations such as "secure" and "always up" into requirements that a tester can pass or fail. The people who own the system decide the targets. Never supply a target as if it were the organization's policy or a legal requirement.

Ask for no real customer data, credentials, network details or known weaknesses. Kinds of data are enough.

## 1. Set the scope

Read any requirements, designs or runbooks the user gives you. Then find out, asking only what is still unknown:

- What the system does, and the worst realistic result if it is down, wrong or exposed
- Who uses it: customers, members or patients, staff, other systems
- Industry, country and any regulator. For a financial institution in the United States, also its type (bank, credit union or other) and its primary federal regulator
- Kinds of data: none, personal or customer information, health data, children's data, card data, credit application data, payment instructions

For a change to an existing system, ask only about what the change affects.

## 2. Interview

Work through [references/topics.md](references/topics.md), starting with the topics where the worst result is most serious. Skip a topic that cannot apply, and record why.

- Ask one question at a time, in plain words. Explain each term the first time.
- Offer two or three realistic choices with what each one costs or risks. Label them as examples, not recommendations from a regulator.
- When the answer is vague, ask for a number, a time period or an observable event.
- When the user does not know, record an open question with a named role to ask. Do not guess.
- When the user wants to stop, write up what you have.

Read [references/us-rules.md](references/us-rules.md) when the system takes card payments, or belongs to a US financial institution. It covers card data and US federal banking rules only. For any other regulated area, such as health or children's data, or another country, record an open question for compliance or counsel. Do not state a rule from memory as a requirement.

## 3. Write the requirements

Use this form for each one:

> **QR-3 Recovery time**
> Requirement: Staff can use order support again within 4 hours of a failure.
> Test: Given the primary database is stopped in the test environment, when the recovery procedure is run, then a test case can be saved within 4 hours.
> Reason: Customers are promised a reply the same day. Source: operations manager, interview.
> Status: Proposed

- Put one measurable target in each requirement.
- State the conditions: load, time window, environment and how it is measured.
- Name the source: a person's role, a policy the user supplied or a cited rule.
- Keep "required by rule" separate from "chosen by the organization".

## 4. Check, then deliver

Look for these problems and fix or flag each one:

- Words that cannot be tested: fast, secure, robust, user-friendly, as needed
- Targets that conflict, such as a 1-hour recovery time that depends on a vendor promising 8 hours
- Data loss targets shorter than the time between backups
- Logs that would hold full card numbers, passwords or more customer data than needed
- Kinds of data with no retention or deletion requirement

Deliver:

1. The requirements, most serious risk first
2. Open questions, each with the role to ask
3. Topics skipped, with the reason
4. Items that need sign-off from compliance, security, legal or the business owner

Everything stays **Proposed** until the named owner approves it.

## Reviewing existing requirements

Run the checks in step 4 and compare coverage with the topics list. Report each gap with a suggested rewrite. Do not change approved requirements without the owner's agreement.
