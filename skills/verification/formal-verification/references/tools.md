# Tools and traps

Checked 2027-01-02. Use fixed versions in a project, and record them with its other dependencies. Ask before installing anything.

| Tool | Good for | Result |
|---|---|---|
| [Hypothesis](https://hypothesis.readthedocs.io) (Python), [FsCheck](https://fscheck.github.io/FsCheck/) (.NET), [fast-check](https://fast-check.dev) (TypeScript), [proptest](https://docs.rs/proptest) (Rust) | Generated cases on real code | Tested |
| [Coyote](https://microsoft.github.io/coyote) (C#) | Trying many orders of async tasks inside one process | Tested |
| [Z3](https://github.com/Z3Prover/z3) | Arithmetic and decision logic | Proven, for the formulas that you wrote |
| [Dafny](https://dafny.org) | New code with its rules proven, then compiled to C#, Python and others | Proven, for the Dafny code |
| [TLA+ with TLC](https://github.com/tlaplus/tlaplus) | Overlap, retries and crashes in a design | Model checked, up to a stated size |

Start with property-based tests. They are the quickest to learn and they run the real code. Add the others where a mistake would be costly and tests cannot reach.

## Traps

- **Impossible assumptions.** Anything can be proven about inputs that cannot exist. First check that some input satisfies the assumptions.
- **A rule that repeats its own guard.** "If the balance is enough, the balance is enough" always holds.
- **A model that nobody compares with the code.** Keep the same steps and names in both, and give every critical rule a test on the code too.
- **Hoping for overlap.** Starting many threads often misses the bug. Hold a lock until every request is waiting, then release it, as [the example](../examples/internal-transfer/test_transfer.py) does.
- **The wrong database.** Locks differ between products and isolation levels. Test on the same product, version and settings as production.
- **Skipped tests.** Test tools often report skipped tests as success. Make a missing database stop the run with an error.
- **A failure for another reason.** A crash is not a counterexample. Put the rule's ID in each assertion message, and use it as `counterexample.text`.

## Z3

`unsat` for the opposite of the rule means proven. `sat` gives a counterexample. `unknown` is inconclusive. See [arithmetic.py](../examples/internal-transfer/model/arithmetic.py). Z3 integers have no size limit, so check overflow separately.

## TLC

TLC needs Java and `tla2tools.jar` from the [TLA+ releases](https://github.com/tlaplus/tlaplus/releases). Exit code 12 means that a safety rule was broken. See [Transfer.tla](../examples/internal-transfer/model/Transfer.tla). Increase the sizes until the run takes a few minutes, and state them.

## .NET

With `FsCheck.Xunit` 3:

```csharp
[Property(MaxTest = 1000)]
public void TransfersPreserveTheTotal(NonNegativeInt a, NonNegativeInt b, PositiveInt[] amounts)
{
    (long A, long B) state = (a.Get, b.Get);
    foreach (var amount in amounts) state = Transfer(state, amount.Get);
    Assert.True(state.A + state.B == (long)a.Get + b.Get, "FIN-001 broken");
}
```

Coyote controls tasks inside the process. It does not control the database, so test database locks with real connections.

## TypeScript

With `fast-check` 5, inside an `async` test:

```typescript
await fc.assert(fc.property(fc.nat(10_000), fc.nat(10_000), fc.array(fc.integer({ min: 1, max: 5_000 })),
  (a, b, amounts) => {
    const end = amounts.reduce(transfer, { a, b });
    assert.equal(end.a + end.b, a + b, "FIN-001 broken");
  }));
```

**Keep the `await`.** In version 5.0.1 a failure arrives after `fc.assert` returns, so without `await` the test is reported as passed.

For overlapping async calls, wrap each read and write with `fc.scheduler()`'s `scheduleFunction`, start the calls, then `await s.waitIdle()`. Keep amounts as whole minor units. A JavaScript number is exact only up to `Number.MAX_SAFE_INTEGER`, so use `bigint` above that.

## Build pipeline

Run `verify.py run` with read-only access to the code, a throwaway database, made-up data and no production secrets. Keep `receipts.json` with the build. It includes the end of each check's output, which is another reason never to use real data.
