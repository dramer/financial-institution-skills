![Charterwise logo: a bank front with a gold check mark](assets/logo.png)

# Charterwise

Financial institution skills for Claude, for people who build software for, or work in, banks and credit unions.

Each skill is built around a financial job and uses [FIBO](https://github.com/edmcouncil/fibo) for its vocabulary.

Anthropic's [financial-services](https://github.com/anthropics/financial-services) repository already covers investment banking, equity research, private equity, fund administration, wealth management and KYC document screening. This one is for retail and community institutions, and avoids repeating that work.

**Status:** early draft. Ten skills are drafted. [CATALOG.md](CATALOG.md) lists the candidates in five groups: setup, general, financial, federal and state.

## Skills

### Setup

Run these first. Other skills use the files they save.

| Skill | What it does |
|---|---|
| [identifier-formats-setup](skills/setup/identifier-formats-setup/SKILL.md) | Asks how your account, member and loan numbers look, and saves tested patterns in your own project. |

### General

Useful in any software project.

| Skill | What it does |
|---|---|
| [pii-masking-check](skills/general/pii-masking-check/SKILL.md) | Finds the code that writes logs and makes sure that no personal data goes into them. Covers JavaScript, TypeScript, React, Python, .NET, Rust and Swift. |
| [hardcoded-secrets-check](skills/general/hardcoded-secrets-check/SKILL.md) | Finds connection strings, passwords and keys in files without showing their values. |
| [breach-notice](skills/general/breach-notice/SKILL.md) | Works out who must be told about a data breach, by when, and how federal rules fit in. Covers **California, Florida, Illinois, New York and Texas** only, and needs review by counsel before use. |

### Financial

For any financial institution.

| Skill | What it does |
|---|---|
| [fibo-vocabulary](skills/financial/fibo-vocabulary/SKILL.md) | Maps data models, API fields and events to FIBO terms, and suggests names that fit your language. |
| [quality-requirements-interview](skills/financial/quality-requirements-interview/SKILL.md) | Interviews the product owner and writes testable requirements for recovery, security, privacy, audit trail, retention and more. |

### Federal

US federal rules, for institutions in every state.

| Skill | What it does |
|---|---|
| [reg-e-dispute-review](skills/federal/reg-e-dispute-review/SKILL.md) | Reviews a US electronic fund transfer dispute, works out the Regulation E deadlines, lists missing facts and drafts a case summary for an analyst. |

### State: Florida

These apply only in Florida. They need review by Florida counsel or compliance before use.

| Skill | What it does |
|---|---|
| [fl-exploitation-hold](skills/state/florida/fl-exploitation-hold/SKILL.md) | Prepares dates, notices and records when a transaction may be delayed for suspected exploitation of an older or vulnerable adult. |
| [fl-fair-access-check](skills/state/florida/fl-fair-access-check/SKILL.md) | Reviews the reasons for denying or ending service, in a decision, policy or code, and gives complaint and attestation dates. |
| [fl-unclaimed-property](skills/state/florida/fl-unclaimed-property/SKILL.md) | Works out dormancy, owner notice and report dates for inactive accounts, checks and safe deposit boxes. |

## Example prompts

- "We may need to hold a wire for an older customer in Florida. What are the steps and dates?"
- "Check our logging code and make sure no PII goes to the logs."
- "We had a data breach that affects people in Texas and California. Who do we tell, and by when?"
- "Look for connection strings and passwords in this project."
- "Set up our account number formats."
- "Interview me about the non-functional requirements for our new dispute intake app."
- "Map this account and transaction schema to FIBO and suggest better field names."
- "A customer called on March 3 about two debit card purchases they don't recognize. What are our Reg E deadlines?"
- "Review these dispute notes and tell me what is missing before we can decide."
- "Draft the case summary for this ATM dispute. The account was opened three weeks ago."

## Install in Claude Code

```bash
claude plugin marketplace add dramer/financial-institution-skills
claude plugin install charterwise@dramer-financial-institution-skills
```

## What it runs, sends and stores

The plugin has no connectors, hooks or servers. Eight skills can run small Python scripts on the machine where Claude is working. They use only the standard library, make no network calls and save nothing:

- `reg-e-dispute-review`, `breach-notice` and the three Florida skills calculate dates.
- `identifier-formats-setup` tests number patterns.
- `pii-masking-check` reads source code and log files.
- `hardcoded-secrets-check` reads project files, and asks git which ones it tracks.

The two checks report file names, line numbers and kinds of data, never the values. They search for names and patterns, so a clean result does not prove that a project is safe. Claude saves your number formats in your own project, only when you run the setup skill.

Anything you give Claude is handled under your own Claude plan and settings, so follow your institution's rules before using real customer data.

## Important

These skills are not legal or compliance advice. They draft work for a qualified person to check. They do not decide claims, move money, file reports or contact customers. Rules change and state law, card network rules and your own policies may require more, so verify every citation and deadline before you rely on it.

## Help and contributions

[Open an issue](https://github.com/dramer/financial-institution-skills/issues/new/choose) to report a bug, correct a legal point, suggest a skill or ask a question. Never post customer data or internal documents. For a security problem, read [SECURITY.md](SECURITY.md) first. Read [CONTRIBUTING.md](CONTRIBUTING.md) before sending a change.

Licensed under [Apache 2.0](LICENSE). FIBO terms are included under the MIT License, see [NOTICE](NOTICE). This project is not affiliated with the EDM Council.
