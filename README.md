![Veriwright logo: the math sign for "in every case", which looks like a V with a gold bar](assets/logo.png)

# Veriwright

Skills for Claude that help teams show their software follows the rules it must never break.

Every system has a few: an order is never charged twice, the last seat is never sold twice, one customer never sees another's data. Veriwright helps you find those rules, agree on them, and check them against the real code. It works for any software, and has extra guidance for banking and payments.

**Status:** early draft. Six skills are drafted. [CATALOG.md](CATALOG.md) lists the candidates.

## Skills

### Verification

The lead skill. Start here if a mistake in your software would cost money, safety, privacy or trust.

| Skill | What it does |
|---|---|
| [formal-verification](skills/verification/formal-verification/SKILL.md) | Finds the rules your software must never break, gets the owner's approval, and checks them with proofs, models and tests on the real code. Includes a [worked example](skills/verification/formal-verification/examples/internal-transfer/README.md) from banking. |

The [proposal (PDF)](docs/veriwright-proposal.pdf) explains the thinking behind it.

### Setup

Run these first. Other skills use the files they save.

| Skill | What it does |
|---|---|
| [identifier-formats-setup](skills/setup/identifier-formats-setup/SKILL.md) | Asks how your customer, account, order and other ID numbers look, and saves tested patterns in your own project. |

### General

Useful in any software project.

| Skill | What it does |
|---|---|
| [pii-masking-check](skills/general/pii-masking-check/SKILL.md) | Finds the code that writes logs and makes sure that no personal data goes into them. Covers JavaScript, TypeScript, React, Python, .NET, Rust and Swift. |
| [hardcoded-secrets-check](skills/general/hardcoded-secrets-check/SKILL.md) | Finds connection strings, passwords and keys in files without showing their values. |
| [breach-notice](skills/general/breach-notice/SKILL.md) | Works out who must be told about a data breach, by when, and how federal rules fit in. Covers **California, Florida, Illinois, New York and Texas** only, and needs review by counsel before use. |
| [quality-requirements-interview](skills/general/quality-requirements-interview/SKILL.md) | Interviews the product owner and writes testable requirements for recovery, security, privacy, audit trail, retention and more. |

## Example prompts

- "What must never go wrong in our booking service? Check that it can't."
- "Can one customer ever see another customer's files in this app?"
- "Claude wrote this payment retry code. Show me whether it can ever charge twice."
- "Check our logging code and make sure no PII goes to the logs."
- "We had a data breach that affects people in Texas and California. Who do we tell, and by when?"
- "Look for connection strings and passwords in this project."
- "Set up our customer and order number formats."
- "Interview me about the non-functional requirements for our new support app."

## Install in Claude Code

```bash
claude plugin marketplace add dramer/veriwright
claude plugin install veriwright@dramer
```

Claude's public directory takes only instructions, text and images from most publishers, so a smaller edition without scripts is prepared for it in [directory-edition](directory-edition/README.md). Its page lists the differences. Install one edition, not both.

## What it runs, sends and stores

The plugin has no connectors, hooks or servers. Five skills can run Python scripts on the machine where Claude is working. The scripts use only the standard library and make no network calls. Only `formal-verification` saves a file:

- `formal-verification` runs the check commands listed in your own registry, and saves the results beside it. Those commands can use other tools, such as your tests and a test database.
- `breach-notice` calculates dates.
- `identifier-formats-setup` tests number patterns.
- `pii-masking-check` reads source code and log files.
- `hardcoded-secrets-check` reads project files, and asks git which ones it tracks.

The two checks report file names, line numbers and kinds of data, never the values. They search for names and patterns, so a clean result does not prove that a project is safe. Claude saves your number formats in your own project, only when you run the setup skill.

Anything you give Claude is handled under your own Claude plan and settings, so follow your organization's rules before using real customer data.

## Important

These skills are not legal or compliance advice. They draft work for a qualified person to check. They do not move money, file reports or contact customers. Rules change and state law, industry standards and your own policies may require more, so verify every citation and deadline before you rely on it.

## Help and contributions

[Open an issue](https://github.com/dramer/veriwright/issues/new/choose) to report a bug, correct a legal point, suggest a skill or ask a question. Never post customer data or internal documents. For a security problem, read [SECURITY.md](SECURITY.md) first. Read [CONTRIBUTING.md](CONTRIBUTING.md) before sending a change.

Created by David Ramer ([dramer](https://github.com/dramer)). Licensed under [Apache 2.0](LICENSE), see [NOTICE](NOTICE).
