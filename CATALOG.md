# Candidate skills

A working list for deciding what to share. Everything not marked **Drafted** is a proposal. US rules are assumed.

Each skill is built around a financial job, not a programming language. Where the job involves code, the skill holds guidance for Node.js, Python, .NET, Rust and React in separate reference files, so Claude loads only the one it needs. Names and definitions follow [FIBO](https://github.com/edmcouncil/fibo). FIBO covers concepts, not controls, so each skill also names the rule or standard it relies on.

## For teams building software

| Skill | What it would help with | Standard alongside FIBO | Order |
|---|---|---|---|
| `fibo-vocabulary` | Consistent names and definitions in models, APIs and events | None | Drafted |
| `quality-requirements-interview` | Testable requirements for recovery, security, privacy, audit trail and retention | Agency safeguards rules, PCI DSS, WCAG | Drafted |
| `card-data-handling` | Keeping card numbers out of logs, screens, storage and tests | PCI DSS | 1 |
| `money-and-rounding` | Exact amounts, currency, rounding and allocation | ISO 4217 | 2 |
| `audit-logging` | Who did what and when, without leaking private data | PCI DSS, FFIEC guidance | 3 |
| `payment-idempotency` | Retries that never pay or post twice | Payment network and provider rules | 4 |
| `payment-reconciliation` | Matching transactions to the ledger and explaining breaks | Nacha, ISO 20022 | 5 |
| `customer-data-privacy` | Design choices: which data to collect, who may see it, how long to keep it | GLBA Safeguards, 12 CFR 748 for credit unions | 6 |
| `accessible-financial-forms` | React forms for applications, transfers and disclosures | WCAG 2.2 | 7 |
| `ai-use-case-risk-review` | Risk questions and controls for a proposed AI feature | NIST AI RMF | 8 |

Suggested language order inside each skill: Node.js and React, then Python, .NET and Rust.

## General skills

Useful in any industry, and needed in almost every financial project.

| Skill | What it would help with | Standard or guidance | Order |
|---|---|---|---|
| `pii-masking-check` | Finding personal data in code, logs, files and test data, then checking that it is masked, tokenized or removed | NIST SP 800-122 | 1 |
| `synthetic-test-data` | Realistic made-up customers, accounts and transactions, so real data stays out of testing | NIST SP 800-188 | 2 |

`pii-masking-check` finds and fixes exposed data in something that already exists. `customer-data-privacy` guides the design before it is built. `card-data-handling` adds the stricter rules for card numbers.

## For operations and compliance teams

| Skill | What it would produce | Public basis | Order |
|---|---|---|---|
| `reg-e-dispute-review` | Deadlines, missing facts and a case summary | Regulation E, 12 CFR 1005.11 | Drafted |
| `complaint-triage` | Category, severity, possible regulation, draft acknowledgement | CFPB complaint categories | 1 |
| `vendor-due-diligence` | Document checklist, gaps and questions | 2023 interagency third-party risk guidance | 2 |
| `regulatory-change-summary` | What changed, who is affected and key dates | Federal Register, agency sites | 3 |
| `adverse-action-reasons` | Check that denial reasons are specific and match the file | Regulation B, 12 CFR 1002.9 | 4 |
| `marketing-compliance-check` | Trigger terms and missing disclosures in an ad | Regulations Z and DD | 5 |

## Left out on purpose

- General coding skills for a single language. Claude already knows these languages, and a directory listing needs to be distinctive.
- KYC document screening, general ledger reconciliation and month-end close, which Anthropic's [financial-services](https://github.com/anthropics/financial-services) repository already covers.
- Anything that approves credit, moves money, files a report or contacts a customer without a person.
- Fraud detection rules and thresholds, because publishing them helps the wrong people.
