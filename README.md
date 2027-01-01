# Financial Institution Skills

Claude skills for people who build software for, or work in, banks and credit unions. Each skill is built around a financial job and uses [FIBO](https://github.com/edmcouncil/fibo) for its vocabulary.

Anthropic's [financial-services](https://github.com/anthropics/financial-services) repository already covers investment banking, equity research, private equity, fund administration, wealth management and KYC document screening. This one is for retail and community institutions, and avoids repeating that work.

**Status:** early draft. Ten skills are drafted. [CATALOG.md](CATALOG.md) lists the candidates in five groups: setup, general, financial, federal and state.

## Skills

| Skill | What it does |
|---|---|
| [identifier-formats-setup](skills/identifier-formats-setup/SKILL.md) | Asks how your account, member and loan numbers look, and saves tested patterns in your own project. |
| [pii-masking-check](skills/pii-masking-check/SKILL.md) | Finds the code that writes logs and makes sure that no personal data goes into them. Covers JavaScript, TypeScript, React, Python, .NET, Rust and Swift. |
| [hardcoded-secrets-check](skills/hardcoded-secrets-check/SKILL.md) | Finds connection strings, passwords and keys in files without showing their values. |
| [fibo-vocabulary](skills/fibo-vocabulary/SKILL.md) | Maps data models, API fields and events to FIBO terms, and suggests names that fit your language. |
| [quality-requirements-interview](skills/quality-requirements-interview/SKILL.md) | Interviews the product owner and writes testable requirements for recovery, security, privacy, audit trail, retention and more. |
| [reg-e-dispute-review](skills/reg-e-dispute-review/SKILL.md) | Reviews a US electronic fund transfer dispute, works out the Regulation E deadlines, lists missing facts and drafts a case summary for an analyst. |
| [fl-exploitation-hold](skills/fl-exploitation-hold/SKILL.md) | **Florida.** Prepares dates, notices and records when a transaction may be delayed for suspected exploitation of an older or vulnerable adult. |
| [fl-breach-notice](skills/fl-breach-notice/SKILL.md) | **Florida.** Works out who must be told about a data breach, by when, and how federal rules fit in. |
| [fl-fair-access-check](skills/fl-fair-access-check/SKILL.md) | **Florida.** Reviews the reasons for denying or ending service, in a decision, policy or code, and gives complaint and attestation dates. |
| [fl-unclaimed-property](skills/fl-unclaimed-property/SKILL.md) | **Florida.** Works out dormancy, owner notice and report dates for inactive accounts, checks and safe deposit boxes. |

### Example prompts

- "We may need to hold a wire for an older customer in Florida. What are the steps and dates?"
- "Check our logging code and make sure no PII goes to the logs."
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
claude plugin install financial-institution-skills@dramer-financial-institution-skills
```

## What it runs, sends and stores

The plugin has no connectors, hooks or servers. Eight skills can run small Python scripts on the machine where Claude is working. They use only the standard library, make no network calls and save nothing:

- `reg-e-dispute-review` and the four Florida skills calculate dates.
- `identifier-formats-setup` tests number patterns.
- `pii-masking-check` reads source code and log files.
- `hardcoded-secrets-check` reads project files, and asks git which ones it tracks.

The two checks report file names, line numbers and kinds of data, never the values. They search for names and patterns, so a clean result does not prove that a project is safe. Claude saves your number formats in your own project, only when you run the setup skill.

Anything you give Claude is handled under your own Claude plan and settings, so follow your institution's rules before using real customer data.

## Important

These skills are not legal or compliance advice. They draft work for a qualified person to check. They do not decide claims, move money, file reports or contact customers. Rules change and state law, card network rules and your own policies may require more, so verify every citation and deadline before you rely on it.

## Help and contributions

Open an issue for questions or corrections, and read [CONTRIBUTING.md](CONTRIBUTING.md) before sending a change. Never post customer data or internal documents. Licensed under [Apache 2.0](LICENSE). FIBO terms are included under the MIT License, see [NOTICE](NOTICE). This project is not affiliated with the EDM Council.
