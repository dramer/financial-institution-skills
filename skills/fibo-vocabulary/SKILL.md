---
name: fibo-vocabulary
description: Names and defines financial concepts using the Financial Industry Business Ontology (FIBO). Use when designing or reviewing data models, API fields, events or documents for bank and credit union software (accounts, customers, transactions, ledgers, payments, cards, loans), or when someone asks for the FIBO term or definition of a concept.
license: Apache-2.0
---

# FIBO vocabulary

Use FIBO as the shared vocabulary so that different systems and teams mean the same thing by the same word.

## Steps

1. List the financial concepts in the user's model, API or document.
2. Look each one up in [references/terms.md](references/terms.md), a small extract of FIBO.
3. Compare definitions, not names. Report each concept as **match**, **narrower**, **broader** or **no match in the extract**.
4. Suggest names in the style of the user's language: `depositAccount` in JSON, TypeScript and React, `deposit_account` in Python and Rust fields, `DepositAccount` for types and .NET properties.
5. Put the FIBO class link in the schema description or code comment, so that the meaning can be traced.

Show the mapping as a table: current name, suggested name, FIBO class, fit, note.

## Rules

- Quote definitions as written. Never invent a FIBO class or link. If a term is not in the extract, say so and point to the [FIBO viewer](https://spec.edmcouncil.org/fibo/).
- Do not rename fields in a published API or a vendor's format. Map them instead.
- FIBO describes what things are. It does not say how to secure, retain, log or disclose them. Use the relevant regulation or security standard for that.
- "Member" is the usual credit union word. Keep it on screen and map it to the FIBO customer terms in the data model.

## Easy mistakes

- FIBO's `CardIdentificationNumber` is a card verification value for some card brands, not the long number on the front of the card. Never map a primary account number to it.
- FIBO defines `DemandDepositAccount` as non-interest-bearing. An interest-bearing checking account is not an exact match.
