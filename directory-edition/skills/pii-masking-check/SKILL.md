---
name: pii-masking-check
description: Checks that personal data does not reach logs. Finds the code that writes logs in JavaScript, TypeScript, React, Python, .NET, Rust and Swift, traces what goes into each log call, and fixes leaks by removing, masking or tokenizing the data. Use when someone asks to find PII in logs, mask or obfuscate personal data, review logging code, or check log output before release.
license: Apache-2.0
---

# PII masking check

Make sure that no personal data is written to logs. Start from the code that creates logs, because fixing it there protects every copy.

Never show a real value that you find. Give the file, line and kind of data. Do not send logs or findings anywhere.

## 1. Find the log calls

List every place that writes a log, using your search tools. Leave out dependencies and build output.

| Language | Search for |
|---|---|
| JavaScript, TypeScript, React | `console.`, `logger.`, `log.`, `process.stdout`, `Sentry.` |
| Python | `print(`, `logging.`, `logger.`, `log.`, `sys.stderr`, `sentry_sdk.` |
| .NET | `Console.Write`, `Debug.Write`, `Trace.Write`, `Log.`, `LogInformation` and the other levels, `LoggerMessage`, `BeginScope` |
| Rust | the macros `println`, `eprintln` and `dbg`, `trace` to `error` from `log` or `tracing`, and `#[instrument` |
| Swift | `print(`, `debugPrint(`, `dump(`, `NSLog`, `os_log`, `Logger` |

Search for the project's own logging helpers too, then for the code that calls them.

If the project has `identifier-formats.json`, also look for the field names and patterns in it. If it does not, say that account and customer numbers can be found only by common names, and offer the `identifier-formats-setup` skill.

Count the calls in each folder and keep the list, so that you can say what was read. In a large project, agree with the user which folders to cover first, and name the rest as not checked.

Give each call that may carry personal data a level:

| Level | Meaning |
|---|---|
| `high` | Identity, account, card and sign-in data |
| `medium` | Contact, birth, location and financial details |
| `review` | A whole object, request or error that may contain either |

## 2. Check what a search does not show

- **Requests:** HTTP logging middleware that records bodies, headers, or URLs with personal data in the path or query
- **Errors:** validation, database and vendor errors that repeat the input
- **Database:** query logging that includes parameter values
- **Other destinations:** crash reports, analytics, traces, metrics labels, audit tables, queues and browser consoles
- **Settings:** debug levels or "sensitive data logging" switched on in production

## 3. Trace each finding

Read the code. Follow the value back to where it comes from and forward to where it is written. Sort each finding as **leak**, **safe** (say why) or **cannot tell** (say what would settle it). For a `review` item, list the fields that the object can hold.

## 4. Choose the fix

Use the first one that still meets the need:

1. **Remove it.** Most log lines need only an event name and a result.
2. **Use an internal ID** that means nothing outside the system.
3. **Use a token or keyed hash (HMAC)** when events for one person must be linked. Keep the key outside the code. A plain hash of a Social Security, phone or account number can be reversed by trying every value.
4. **Mask it**, such as the last 4 digits, only when a person needs to recognize it.

Never log passwords, PINs, card verification codes, full card numbers, full Social Security numbers or sign-in tokens, even masked.

Log named fields that are on an approved list. Do not log a whole object and hide parts of it, because new fields leak by default. Add central redaction as a second layer, using the guide for the language:

- Node.js and React: [references/javascript.md](references/javascript.md)
- Python: [references/python.md](references/python.md)
- .NET: [references/dotnet.md](references/dotnet.md)
- Rust: [references/rust.md](references/rust.md)
- Swift: [references/swift.md](references/swift.md)

Show the proposed changes and wait for approval before editing, unless the user has already asked for fixes.

## 5. Prove it

Add a test that logs a made-up person and fails if any of their values appear. Then run the application's tests with made-up data, and search the log files for each made-up value, with and without its dashes and spaces.

Search the changed code again for log calls. Offer to keep the test in the build pipeline.

## Output

1. **Result:** the number of leaks by level, the folders that were read, and what was not checked
2. **Findings:** file and line, kind of data, where it goes, fix
3. **Existing logs:** if a leak has already run in production, tell the user to involve security and privacy staff about access, deletion and notice. Do not delete logs, because they may be evidence or under a retention rule.

Do not say that the code is free of personal data. Say what was checked and what was found.
