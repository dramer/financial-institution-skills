![Veriwright logo: the math sign for "in every case", which looks like a V with a gold bar](assets/logo.png)

# Veriwright

Skills for Claude that help teams show their software follows the rules it must never break.

Every system has a few: an order is never charged twice, the last seat is never sold twice, one customer never sees another's data. Veriwright helps you find those rules, agree on them, and check them against the real code. It works for any software, and has extra guidance for banking and payments.

**Status:** early draft.

## Skills

| Skill | What it does |
|---|---|
| [formal-verification](skills/formal-verification/SKILL.md) | The lead skill. Finds the rules your software must never break, gets the owner's approval, and checks them with tests, models and proofs that run in your own project. |
| [pii-masking-check](skills/pii-masking-check/SKILL.md) | Guides a review of the code that writes logs, so that no personal data goes into them. Covers JavaScript, TypeScript, React, Python, .NET, Rust and Swift. |
| [hardcoded-secrets-check](skills/hardcoded-secrets-check/SKILL.md) | Guides a search for connection strings, passwords and keys in files, without showing their values. |
| [identifier-formats-setup](skills/identifier-formats-setup/SKILL.md) | Asks how your customer, account, order and other ID numbers look, and saves the patterns in your own project. |
| [quality-requirements-interview](skills/quality-requirements-interview/SKILL.md) | Interviews the product owner and writes testable requirements for recovery, security, privacy, audit trail, retention and more. |

## Example prompts

- "What must never go wrong in our booking service? Check that it can't."
- "Can one customer ever see another customer's files in this app?"
- "Claude wrote this payment retry code. Show me whether it can ever charge twice."
- "Check our logging code and make sure no PII goes to the logs."
- "Look for connection strings and passwords in this project."
- "Set up our customer and order number formats."
- "Interview me about the non-functional requirements for our new support app."

## Two editions

This is the directory edition. It holds instructions, reference pages and one JSON template, and no programs. Claude does the searching and writes the tests in your project, with the tools that you already have.

The [full edition](https://github.com/dramer/veriwright) on GitHub adds tested scripts:

| | This edition | Full edition |
|---|---|---|
| Rules and approvals | A page in your project. Claude compares the wording and asks again if it changed | A script ends the approval when the wording changes |
| Results | Claude records what it ran and saw | A script runs each check and saves the result with a fingerprint of every file |
| Build pipeline | Your own tests can run there | Adds a gate that fails when a rule is broken, unapproved or out of date |
| Logs and secrets | Claude searches and reads the code, so results can vary from one run to the next | Adds a repeatable scan |
| Worked example | None | A bank transfer, with a proof, a model and broken versions |

Install one edition, not both.

## What it runs, sends and stores

The plugin has no scripts, connectors, hooks or servers, and it sends nothing anywhere. Its instructions ask Claude to:

- read and search the project files and logs that you point it at
- run your project's tests, and proof or scanning tools that you have installed. Your tests may use your own services, such as a test database
- save rules, results, tests and number formats in your own project

Claude asks before it installs a tool. Anything you give Claude is handled under your own Claude plan and settings, so follow your organization's rules before using real customer data.

## Important

These skills are not legal or compliance advice. They draft work for a qualified person to check. A clean result does not prove that a project is safe. Rules change, and industry standards and your own policies may require more, so verify every citation before you rely on it.

## Help

[Open an issue](https://github.com/dramer/veriwright/issues/new/choose) to report a bug, suggest a skill or ask a question. Never post customer data or internal documents. For a security problem, read the [security page](https://github.com/dramer/veriwright/blob/main/SECURITY.md) first.

Created by David Ramer ([dramer](https://github.com/dramer)). Copyright 2027 David Ramer. Licensed under [Apache 2.0](LICENSE).
