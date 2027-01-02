---
name: identifier-formats-setup
description: Sets up an organization's own ID and number formats (customer, account, order, employee, patient, member, loan) as regular expressions that other skills can read. Asks for each format, builds the pattern, tests it on made-up numbers and saves it in the organization's own project. Use before a PII or card data check, or when someone asks for a regex for account, customer or other ID numbers.
license: Apache-2.0
---

# Identifier formats setup

Customer, account and order numbers look different in every organization. This setup records the formats once, so that other skills can recognize them.

**Never ask for a real customer, account or other ID number.** Ask for a description of the format. If the user pastes what may be a real number, do not repeat or save it, and make up an example with the same shape.

## 1. Ask

First ask which identifiers the organization uses: customer or member, account, order, employee, patient, loan, application or other. Then, for each one, ask one question at a time:

1. How long is it? Can the length vary, and are leading zeros kept?
2. Digits only, or letters too? Any fixed prefix, suffix or separator?
3. Is it ever written in more than one way, such as with and without dashes?
4. Does part of it mean something, such as a location, a product or a check digit?
5. What is it called in code, databases and reports? For example, `acctRef` or `share_no`.

If the user does not know, suggest who might: the administrator of the main system or the data team.

Do not ask about card numbers, Social Security numbers or ABA routing numbers. They follow public formats.

## 2. Build each pattern

- Use `\b` at both ends, exact lengths and fixed prefixes.
- Keep to syntax that works in JavaScript, Python, .NET, Rust and Swift. Avoid lookarounds, backreferences and repeats inside repeats.
- Write one pattern per format rather than one that covers everything.
- When a format is only digits, say plainly that the pattern will also match other numbers. Rely on `field_names` to recognize it in code.

## 3. Save and test

Copy [assets/identifier-formats.example.json](assets/identifier-formats.example.json) to `identifier-formats.json` in the root of the user's project, and replace the example. Use `high` for numbers that identify an account or a person, and `medium` for the rest. Give at least two made-up examples that should match and two that should not.

Then test each pattern by running it, in the project's own language or any that is available:

- Each example that should match is matched as a whole, also in the middle of a sentence.
- No example that should not match is matched.
- See which everyday values it also matches: a year, a date with and without dashes, a time in milliseconds, a ZIP code, a phone number, an amount, an IP address, a version and a UUID.

Fix every wrong result. Explain each everyday value that matches, and let the user decide whether the pattern is narrow enough. If you cannot run code here, say that the patterns are **not tested**.

## 4. Keep it private

The file describes internal formats, so it belongs in the organization's private project. Before saving, check whether the project's repository is public. If it is, or you cannot tell, add the file to `.gitignore` and say so. Never add it to a shared or public skills repository.

## Output

Show each format in one line: its name, its pattern in plain words, the test result and any warning. Then say how to use the file, for example with the `pii-masking-check` skill, which looks for it in the root of the project.
