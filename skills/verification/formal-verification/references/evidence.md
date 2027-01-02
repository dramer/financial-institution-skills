# What each label means

| Label | What happened | What you may say |
|---|---|---|
| **Proven** | A solver or proof tool found no exception under the stated assumptions | "Proven for this model" or "proven for this code", whichever it covered |
| **Model checked** | A tool explored every state of a model, up to a stated size | "Holds in every state of a model with 3 requests" |
| **Tested** | Tests ran the code and found no failure | "No failure in 150 generated cases", or "in all 72 combinations of status and role" if you listed every one |
| **Never shown to fail** | The check passed, but has no broken version to compare with | Say that the check itself is untested |
| **Disproven** | There is a counterexample | "Breaks when two requests arrive together", with the steps |
| **Inconclusive** | Unknown, time limit, missing tool, unexpected error, the broken version was not caught, or the fixed version failed | "We do not know" |
| **Out of date** | The rule, check or a listed file changed after the run | Run it again before saying anything |
| **Not run** | No result | "Not checked" |

## Two questions for every result

1. **Model or code?** A model is a description of the code, and someone can describe it wrongly. A result about a model supports the design only.
2. **Under which assumptions?** A proof about whole numbers says nothing about overflow. A model with atomic commits says nothing about a service that writes to two databases.

## Four kinds of correct

| Kind | Question | Who answers |
|---|---|---|
| Business | Is this the right problem? | Business owner |
| Specification | Does the rule say what the business means? | Rule owner |
| Implementation | Does the code follow the rule? | The checks |
| Outcome | Did it help? | Measurements after release |

This skill helps with the second and third. The first and last need people and real results.
