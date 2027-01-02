# Worked example: internal transfer

A made-up transfer between two accounts, in Python and PostgreSQL. It shows the method, which is the same for software that does not handle money: a stock move, a booking or a plan limit breaks in the same places. It is not ready for production use.

| Rule | Model or proof | Test on the real code | Broken version that the test must catch |
|---|---|---|---|
| FIN-001 Conservation | Z3, for the arithmetic | Generated transfers, and a forced failure between debit and credit | No transaction around the two updates |
| FIN-002 One posting for each key | TLA+, with crashes and lost replies | Six requests with one key, forced to overlap | The key is saved after posting |
| CON-001 Balance limit | TLA+, with overlapping requests | Six transfers forced to overlap, with money for only some | The balance is read without a lock |

## Run it

You need Python, Java, a PostgreSQL database with `test` in its name, and `tla2tools.jar` from the [TLA+ releases](https://github.com/tlaplus/tlaplus/releases). It was last run with Python 3.13, PostgreSQL 16 and TLC 1.7.4. The tests create their own schema and remove it at the end.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
export VERIFY_DATABASE_URL="postgresql://postgres@localhost/verify_test"
export TLA_JAR=/path/to/tla2tools.jar
.venv/bin/python ../../scripts/verify.py run registry.json
```

Every check passes and every broken version is caught. **The gate still fails**, because no person has approved the rules. That is on purpose.

## What this does not show

- Whether these are the right rules for your organization
- Permissions, holds, fees, other currencies, or transfers to another system
- Other programs that change the same accounts
- Anything about a different database product or isolation level
- That the model and the code match in every detail. People compared them by reading

A `CHECK` constraint on the balance would be a good second layer. It is left out here so that the tests exercise the locking.
