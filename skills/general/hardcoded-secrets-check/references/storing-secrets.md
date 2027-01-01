# Where secrets should go

Prefer no secret at all. A managed identity or single sign-on between services leaves nothing to store or leak. When a secret is needed, use the platform's secret store in production, and a local file outside git for development.

| Stack | Development | Read it in code |
|---|---|---|
| Node.js | `.env`, listed in `.gitignore` | `process.env.DB_PASSWORD` |
| React and other browser code | None. Build-time variables are visible to every user. | Call your own server, which holds the secret |
| Python | `.env`, listed in `.gitignore` | `os.environ["DB_PASSWORD"]` |
| .NET | `dotnet user-secrets set "Db:Password"`, which keeps it outside the project | `builder.Configuration["Db:Password"]` |
| Rust | `.env`, listed in `.gitignore` | `std::env::var("DB_PASSWORD")` |
| iOS | None in the app. Get a short-lived token from your server after sign-in and keep it in the Keychain. | Keychain Services |

- Stop with a clear error when a secret is missing. Do not fall back to a default value.
- Commit a `.env.example` file with names and no values.
- Typing a secret in a command can save it in the shell history. Use a prompt or the store's own screen.
- Give each environment and each application its own secret, with the least access that works.
- For databases, prefer sign-in methods without a password, such as integrated security or a managed identity.
