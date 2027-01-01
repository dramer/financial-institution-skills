# Financial Institution Skills

Claude skills for people who build software for, or work in, banks and credit unions. Each skill is built around a financial job and uses [FIBO](https://github.com/edmcouncil/fibo) for its vocabulary.

Anthropic's [financial-services](https://github.com/anthropics/financial-services) repository already covers investment banking, equity research, private equity, fund administration, wealth management and KYC document screening. This one is for retail and community institutions, and avoids repeating that work.

**Status:** early draft. Three skills are drafted. [CATALOG.md](CATALOG.md) lists the candidates in four groups: general, financial, federal and state.

## Skills

| Skill | What it does |
|---|---|
| [fibo-vocabulary](skills/fibo-vocabulary/SKILL.md) | Maps data models, API fields and events to FIBO terms, and suggests names that fit your language. |
| [quality-requirements-interview](skills/quality-requirements-interview/SKILL.md) | Interviews the product owner and writes testable requirements for recovery, security, privacy, audit trail, retention and more. |
| [reg-e-dispute-review](skills/reg-e-dispute-review/SKILL.md) | Reviews a US electronic fund transfer dispute, works out the Regulation E deadlines, lists missing facts and drafts a case summary for an analyst. |

### Example prompts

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

The plugin has no connectors, hooks or servers. The Regulation E skill can run one small Python script (standard library only) that calculates dates on the machine where Claude is working. The script makes no network calls and saves nothing. Anything you give Claude is handled under your own Claude plan and settings, so follow your institution's rules before using real customer data.

## Important

These skills are not legal or compliance advice. They draft work for a qualified person to check. They do not decide claims, move money, file reports or contact customers. Rules change and state law, card network rules and your own policies may require more, so verify every citation and deadline before you rely on it.

## Help and contributions

Open an issue for questions or corrections, and read [CONTRIBUTING.md](CONTRIBUTING.md) before sending a change. Never post customer data or internal documents. Licensed under [Apache 2.0](LICENSE). FIBO terms are included under the MIT License, see [NOTICE](NOTICE). This project is not affiliated with the EDM Council.
