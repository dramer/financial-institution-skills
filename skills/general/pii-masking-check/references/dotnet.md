# .NET

Use message templates with named values, never string interpolation. Mark sensitive values with a data classification, and let the logger redact them. This needs `Microsoft.Extensions.Telemetry` and `Microsoft.Extensions.Compliance.Redaction`. See [Microsoft's guide](https://learn.microsoft.com/en-us/dotnet/core/extensions/data-redaction).

```csharp
builder.Logging.EnableRedaction();
builder.Services.AddRedaction(redaction =>
{
    // ErasingRedactor removes the value. It is also the fallback.
    redaction.SetRedactor<ErasingRedactor>(AppTaxonomy.Personal);
});

public static partial class Log
{
    [LoggerMessage(0, LogLevel.Information, "Profile saved for {MemberId}, {Email}")]
    public static partial void ProfileSaved(ILogger logger, string memberId, [PersonalData] string email);
}
```

`AppTaxonomy.Personal` is a `DataClassification` that you define, and `PersonalData` is your attribute derived from `DataClassificationAttribute`.

- Redaction applies to classified values in source-generated log methods. A plain `LogInformation("... {Email}", email)` is not redacted.
- In Serilog, `{@Member}` writes every property. Log single properties or use a destructuring policy.
- In Entity Framework Core, `EnableSensitiveDataLogging()` writes parameter values. Keep it out of production.
- Records print all their properties in `ToString()`. Override it for types that hold personal data.
- Check `UseHttpLogging` fields. Bodies and query strings should be off.

## Test

Use `FakeLogger` from `Microsoft.Extensions.Diagnostics.Testing` for what the code passes in. To test redaction itself, capture the real provider's output.
