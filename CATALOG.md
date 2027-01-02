# Candidate skills

A working list for deciding what to share. Veriwright is for any software. The financial, federal and state groups add to it for teams that need them. Everything not marked **Drafted** is a proposal. Numbers show the suggested order within each group.

| Group | What belongs there |
|---|---|
| [Verification](#verification) | Showing that important rules hold in real code. The lead group |
| [Setup](#1-setup) | Run once per organization or project, so that the other skills fit it |
| [General](#2-general) | Useful in any software project |
| [Financial](#3-financial) | Extra help for software that handles money, and not built around one law. Nothing drafted yet |
| [Federal](#4-federal) | Built around US federal rules for banks and credit unions |
| [State](#5-state) | Built around a law that only some states have |

Each skill is built around a job, not a programming language. Where the job involves code, the skill holds guidance for Node.js, Python, .NET, Rust and React in separate reference files, so Claude loads only the one it needs. Each skill names the rule or standard it relies on.

## Verification

| Skill | What it does | Standard or guidance | Order |
|---|---|---|---|
| [`formal-verification`](skills/verification/formal-verification/SKILL.md) | Finding rules that must always hold, getting them approved, and checking them with proofs, models and tests on real code | None | Drafted |

## 1. Setup

| Skill | What it does | Used by | Order |
|---|---|---|---|
| [`identifier-formats-setup`](skills/setup/identifier-formats-setup/SKILL.md) | Asks how the organization's customer, account, order and other ID numbers look, then builds and tests the patterns. They stay in the organization's own project. | `pii-masking-check`, `card-data-handling` | Drafted |

## 2. General

| Skill | What it would help with | Standard or guidance | Order |
|---|---|---|---|
| [`pii-masking-check`](skills/general/pii-masking-check/SKILL.md) | Finding the code that writes logs, and making sure that no personal data goes into them | NIST SP 800-122, OWASP Logging Cheat Sheet | Drafted |
| [`hardcoded-secrets-check`](skills/general/hardcoded-secrets-check/SKILL.md) | Finding connection strings, passwords and keys in files without showing them, then moving and rotating them | OWASP Secrets Management Cheat Sheet | Drafted |
| [`breach-notice`](skills/general/breach-notice/SKILL.md) | Who must be told about a data breach, by when, and how federal notice rules fit in. One page for each state: California, Florida, Illinois, New York and Texas so far | Each state's breach law | Drafted |
| [`quality-requirements-interview`](skills/general/quality-requirements-interview/SKILL.md) | Testable requirements for recovery, security, privacy, audit trail and retention | WCAG, PCI DSS, US banking safeguards rules | Drafted |
| `synthetic-test-data` | Realistic made-up people, orders, accounts and transactions, so real data stays out of testing | NIST SP 800-188 | 1 |
| `ai-use-case-risk-review` | Risk questions and controls for a proposed AI feature | NIST AI RMF | 2 |

## 3. Financial

| Skill | What it would help with | Standard or guidance | Order |
|---|---|---|---|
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
| `customer-data-privacy` | Design choices: which data to collect, who may see it, how long to keep it | Interagency safeguards guidelines, 12 CFR 748 for credit unions | 1 |
| `complaint-triage` | Category, severity, possible regulation, draft acknowledgement | CFPB complaint categories | 2 |
| `vendor-due-diligence` | Document checklist, gaps and questions | 2023 interagency third-party risk guidance | 3 |
| `regulatory-change-summary` | What changed, who is affected and key dates | Federal Register, agency sites | 4 |
| `adverse-action-reasons` | Check that denial reasons are specific and match the file | Regulation B, 12 CFR 1002.9 | 5 |
| `marketing-compliance-check` | Trigger terms and missing disclosures in an ad | Regulations Z and DD | 6 |

## 5. State

A topic that every state regulates, such as breach notice, is one skill in the general or financial group, with a page for each state. This group is for rules that only some states have. It is empty for now.

State skills start with the state's abbreviation, so nobody applies one in the wrong place. Each one states the law's edition and the date it was checked. If this group grows, each state can become its own plugin.

## How overlapping skills divide the work

- `customer-data-privacy` guides the design. `pii-masking-check` finds personal data that existing code writes to logs. `hardcoded-secrets-check` finds credentials in files. `card-data-handling` adds the stricter rules for card numbers.
- `breach-notice` summarizes state laws, so it needs review by counsel before use. It says so when a state is not covered yet.
- Federal skills never assume state law. State skills say where federal law also applies.

## Left out on purpose

- General coding skills for a single language. Claude already knows these languages, and a directory listing needs to be distinctive.
- KYC document screening, general ledger reconciliation and month-end close, which Anthropic's [financial-services](https://github.com/anthropics/financial-services) repository already covers.
- Anything that approves credit, moves money, files a report or contacts a customer without a person.
- Fraud detection rules and thresholds, because publishing them helps the wrong people.
