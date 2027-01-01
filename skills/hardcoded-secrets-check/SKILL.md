---
name: hardcoded-secrets-check
description: Finds connection strings, passwords, API keys, tokens and private keys written in code, settings files and scripts, without ever showing their values. Helps move them to a secret store and rotate them. Use when someone asks to find hardcoded secrets, credentials, passwords or connection strings, or wants a check before committing or publishing a repository.
license: Apache-2.0
---

# Hardcoded secrets check

Find secrets that are written in files, and help the user replace them safely.

**Never show a secret.** Do not print it, quote the line that holds it, put it in a command or try to use it. Give the file, line and kind. If you open a file that holds one, describe it without the value.

## 1. Scan the files

```bash
python3 scripts/find_secrets.py PATH_TO_PROJECT
```

The script reports connection strings, database addresses with passwords, named passwords and keys, known token types and key files. It also says whether git tracks the file. It skips placeholders, so it can miss a weak real password such as `changeme`.

## 2. Scan the history

A secret that was deleted from the code is still in git history. If `gitleaks` is installed, run this from the repository root:

```bash
gitleaks git --redact
```

Always keep `--redact`. Without it, the output shows the values. If no history scanner is installed, say that history was not checked and suggest one. Do not install it without asking.

## 3. Check each finding

Read around the line and sort the finding as **real**, **test only**, **placeholder** or **cannot tell**. Treat "cannot tell" as real. A development password still counts if it is used anywhere else or opens a system that holds real data.

Also look for:

- Secrets in build pipelines, container files, infrastructure code, notebooks and documentation
- Keys inside web or mobile apps. Anything shipped to a browser or phone can be read, so it belongs on a server.
- Secrets that the application writes to its logs (see `pii-masking-check`)

## 4. Fix in this order

1. **Rotate first.** The owner creates a new secret and turns off the old one. Removing it from the code does not make it safe, because others may have copied it.
2. **Move it** out of the code, using [references/storing-secrets.md](references/storing-secrets.md).
3. **Check access logs** for use of the old secret. The security team decides whether it is an incident.
4. **Prevent the next one** with a scan before each commit and in the build pipeline, plus push protection on the git host.

Do not rotate a secret, rewrite git history or close access yourself. Explain the step and who should do it. Rewriting history affects everyone who uses the repository, and does not replace rotation.

## Output

1. **Result:** the number of findings by kind, the number tracked by git, and whether history was checked
2. **Findings:** file and line, kind, sorted as above, who should rotate it
3. **Next steps** in the order above

Do not say that the project has no secrets. Say what was checked and what was found.
