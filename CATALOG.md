# Candidate skills

A working list for deciding what to share. Everything not marked **Drafted** is a proposal. Numbers show the suggested order within each group.

| Group | What belongs there |
|---|---|
| [Setup](#1-setup) | Run once per institution or project, so that the other skills fit it |
| [General](#2-general) | Useful in any industry |
| [Financial](#3-financial) | Useful at any financial institution, and not built around one law |
| [Federal](#4-federal) | Built around US federal rules for banks and credit unions |
| [State](#5-state) | Built around one state's law, starting with Florida |

Each skill is built around a job, not a programming language. Where the job involves code, the skill holds guidance for Node.js, Python, .NET, Rust and React in separate reference files, so Claude loads only the one it needs. Names and definitions follow [FIBO](https://github.com/edmcouncil/fibo). FIBO covers concepts, not controls, so each skill also names the rule or standard it relies on.

## 1. Setup

| Skill | What it does | Used by | Order |
|---|---|---|---|
| [`identifier-formats-setup`](skills/setup/identifier-formats-setup/SKILL.md) | Asks how the institution's account, member and loan numbers look, then builds and tests the patterns. They stay in the institution's own project. | `pii-masking-check`, `card-data-handling` | Drafted |

## 2. General

| Skill | What it would help with | Standard or guidance | Order |
|---|---|---|---|
| [`pii-masking-check`](skills/general/pii-masking-check/SKILL.md) | Finding the code that writes logs, and making sure that no personal data goes into them | NIST SP 800-122, OWASP Logging Cheat Sheet | Drafted |
| [`hardcoded-secrets-check`](skills/general/hardcoded-secrets-check/SKILL.md) | Finding connection strings, passwords and keys in files without showing them, then moving and rotating them | OWASP Secrets Management Cheat Sheet | Drafted |
| [`breach-notice`](skills/general/breach-notice/SKILL.md) | Who must be told about a data breach, by when, and how federal notice rules fit in. One page for each state: California, Florida, Illinois, New York and Texas so far | Each state's breach law | Drafted |
| `synthetic-test-data` | Realistic made-up people, accounts and transactions, so real data stays out of testing | NIST SP 800-188 | 1 |
| `ai-use-case-risk-review` | Risk questions and controls for a proposed AI feature | NIST AI RMF | 2 |

## 3. Financial

| Skill | What it would help with | Standard alongside FIBO | Order |
|---|---|---|---|
| [`fibo-vocabulary`](skills/financial/fibo-vocabulary/SKILL.md) | Consistent names and definitions in models, APIs and events | None | Drafted |
| [`quality-requirements-interview`](skills/financial/quality-requirements-interview/SKILL.md) | Testable requirements for recovery, security, privacy, audit trail and retention | Agency safeguards rules, PCI DSS, WCAG | Drafted |
| `card-data-handling` | Keeping card numbers out of logs, screens, storage and tests | PCI DSS | 1 |
| `money-and-rounding` | Exact amounts, currency, rounding and allocation | ISO 4217 | 2 |
| `audit-logging` | Who did what and when, without leaking private data | PCI DSS, FFIEC guidance | 3 |
| `payment-idempotency` | Retries that never pay or post twice | Payment network and provider rules | 4 |
| `payment-reconciliation` | Matching transactions to the ledger and explaining breaks | Nacha, ISO 20022 | 5 |
| `accessible-financial-forms` | React forms for applications, transfers and disclosures | WCAG 2.2 | 6 |

## 4. Federal

Which rules apply depends on the type of institution and its regulator, so each skill asks before it cites one.

| Skill | What it would produce | Public basis | Order |
|---|---|---|---|
| [`reg-e-dispute-review`](skills/federal/reg-e-dispute-review/SKILL.md) | Deadlines, missing facts and a case summary | Regulation E, 12 CFR 1005.11 | Drafted |
| `customer-data-privacy` | Design choices: which data to collect, who may see it, how long to keep it | Interagency safeguards guidelines, 12 CFR 748 for credit unions | 1 |
| `complaint-triage` | Category, severity, possible regulation, draft acknowledgement | CFPB complaint categories | 2 |
| `vendor-due-diligence` | Document checklist, gaps and questions | 2023 interagency third-party risk guidance | 3 |
| `regulatory-change-summary` | What changed, who is affected and key dates | Federal Register, agency sites | 4 |
| `adverse-action-reasons` | Check that denial reasons are specific and match the file | Regulation B, 12 CFR 1002.9 | 5 |
| `marketing-compliance-check` | Trigger terms and missing disclosures in an ad | Regulations Z and DD | 6 |

## 5. State

A topic that every state regulates, such as breach notice, is one skill in the general or financial group, with a page for each state. This group holds rules that only some states have, and skills that cover one state so far. `fl-unclaimed-property` and `fl-exploitation-hold` can move to a shared skill once other states are added.

State skills start with the state's abbreviation, so nobody applies one in the wrong place. Each one states the law's edition and the date it was checked. If this group grows, each state can become its own plugin.

### Florida

| Skill | What it would produce | Public basis | Order |
|---|---|---|---|
| [`fl-exploitation-hold`](skills/state/florida/fl-exploitation-hold/SKILL.md) | Steps, dates and records when a transaction is delayed because an adult aged 65 or older, or a vulnerable adult, may be a victim of financial exploitation | [s. 415.10341](https://m.flsenate.gov/Statutes/415.10341), Florida Statutes | Drafted |
| [`fl-fair-access-check`](skills/state/florida/fl-fair-access-check/SKILL.md) | Questions on whether a decision to deny or end service rests on customer-specific risk, plus the yearly attestation date | [s. 655.0323](https://m.flsenate.gov/Statutes/655.0323), Florida Statutes | Drafted |
| [`fl-unclaimed-property`](skills/state/florida/fl-unclaimed-property/SKILL.md) | Dormancy, notice and reporting dates for inactive accounts | Chapter 717, Florida Statutes, as changed by [chapter 2026-174](https://www.flsenate.gov/Session/Bill/2026/1452) | Drafted |

All three skills summarize the 2026 Florida Statutes. They need review by Florida counsel or compliance before use.

## How overlapping skills divide the work

- `customer-data-privacy` guides the design. `pii-masking-check` finds personal data that existing code writes to logs. `hardcoded-secrets-check` finds credentials in files. `card-data-handling` adds the stricter rules for card numbers.
- `breach-notice` summarizes state laws, so it needs review by counsel before use. It says so when a state is not covered yet.
- Federal skills never assume state law. State skills say where federal law also applies.

## Left out on purpose

- General coding skills for a single language. Claude already knows these languages, and a directory listing needs to be distinctive.
- KYC document screening, general ledger reconciliation and month-end close, which Anthropic's [financial-services](https://github.com/anthropics/financial-services) repository already covers.
- Anything that approves credit, moves money, files a report or contacts a customer without a person.
- Fraud detection rules and thresholds, because publishing them helps the wrong people.
