# Node.js and React

## Node.js with pino

```js
const pino = require("pino");

const SENSITIVE = ["ssn", "email", "phone", "accountNumber", "cardNumber", "password", "token"];

const logger = pino({
  redact: {
    // "ssn" covers the top level and "*.ssn" covers one level down.
    paths: [...SENSITIVE, ...SENSITIVE.map((key) => `*.${key}`), "req.headers.authorization", "req.headers.cookie"],
    censor: "[REDACTED]",
  },
});

logger.info({ memberId: member.id, result: "updated" }, "profile saved");
```

- Paths are case sensitive and match only the depth that they name. `*.ssn` does not reach `a.b.ssn`.
- Redaction covers fields, not the message text. `` logger.info(`SSN ${ssn}`) `` still leaks.
- Paths must come from code, never from user input.

With winston, use a custom format that copies only approved fields, and put it before `format.json()`.

## Express and other servers

Log the route pattern (`/members/:id`), not the full URL. Do not log bodies. If `morgan` or `pino-http` is in use, check its format and serializers.

## React and browsers

- Remove `console` calls that take state, props, form values or API responses. Anyone with access to the browser can read them, and some monitoring tools collect them.
- In crash reporting, filter events before they are sent, such as with Sentry's `beforeSend`, and leave out form values and breadcrumbs that hold input.
- Mask all inputs in session replay tools.
- Keep personal data out of URLs, because browsers, proxies and analytics record them.

## Test

```js
const { Writable } = require("node:stream");

test("logs hold no personal data", () => {
  let output = "";
  const stream = new Writable({ write(chunk, _, done) { output += chunk; done(); } });
  const logger = createLogger(stream); // your factory: (stream) => pino(options, stream)
  logger.info({ ssn: "900-00-0001", member: { email: "pat@example.com" } }, "saved");
  expect(output).not.toMatch(/900-00-0001|pat@example\.com/);
});
```
