# Swift (iOS and macOS)

Use `Logger` from the `os` framework, and state the privacy of every value. See [OSLogPrivacy](https://developer.apple.com/documentation/os/oslogprivacy).

```swift
import os

let logger = Logger(subsystem: "com.example.app", category: "profile")

logger.info("Profile saved for \(member.id, privacy: .public)")
logger.debug("Lookup for \(member.email, privacy: .private(mask: .hash))")
```

- Do not rely on the default. Strings are normally private, but numbers are public, so an account number stored as an integer would be written in clear text.
- Private values can still be visible while a debugger is attached. Leave out the most sensitive data completely.
- `print`, `debugPrint`, `dump` and `NSLog` have no privacy options. Remove them or replace them with `Logger`.
- Check crash reporting and analytics tools, which receive their own copies.
- Give types that hold personal data a safe `description` through `CustomStringConvertible`, and a safe `customMirror` if `dump` or reflection is used.
