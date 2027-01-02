# Registry format

One JSON file, `verification/registry.json`, with a list named `invariants`. `receipts.json` is written beside it. [The example](../examples/internal-transfer/registry.json) is complete.

| Rule field | Value |
|---|---|
| `id`, `name` | Short ID, such as `ORD-001` or `FIN-001`, and a name |
| `criticality` | `critical` or `normal`. A critical rule must pass everything |
| `statement` | One plain sentence for the owner |
| `property` | The exact version that a program can check |
| `scope`, `assumptions`, `exclusions` | Where it applies, what must be true, what is left out |
| `source` | The document and section. Write "Proposed, not in the requirements" if you suggested it |
| `owner` | A role. Write "To be named" after it if nobody is known |
| `approval` | `null`, or `by`, `role`, `date` and `digest` |
| `checks` | The list below |

Changing any field above `approval` ends the approval.

| Check field | Value |
|---|---|
| `id` | Unique within the rule |
| `method` | `proof`, `model-check` or `test` |
| `target` | `model` or `implementation` |
| `command` | A list, run from the registry's folder without a shell. `{python}` is the Python that runs the script, `${NAME}` an environment variable, `${VERIFY_TMP}` a temporary folder |
| `env` | Optional settings for the real run |
| `files` | Every file that the result depends on: the code, the tests and the dependency lock file. Patterns work, such as `../src/**/*.py` |
| `limits` | What this check does not cover. Repeat nothing from `exclusions` |
| `timeout_seconds` | For each run. The default is 300 |
| `counterexample` | `exit_codes`, and `text` that must appear in the output. Anything else that fails is inconclusive |
| `control` | `command` and `env` for a broken version, which the check must catch |
| `reference` | Optional `command` and `env` for a fixed version, which the check must pass |

Choose the broken or fixed version with an environment variable. `verify.py` removes those variables from the real run, so one left set in the shell does no harm.

One check gives one label and stops at its first failure. Split a rule into several checks when it can break in separate ways.
