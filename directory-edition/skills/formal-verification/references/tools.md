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
- **Hoping for overlap.** Starting many threads often misses the bug. Either hold a lock until every request is waiting, or pause one request between its database calls while another runs. The second way also finds bugs that come before the first lock.
- **The wrong database.** Locks differ between products and isolation levels. Test on the same product, version and settings as production.
- **Skipped tests.** Test tools often report skipped tests as success. A name filter that matches nothing may also pass. Make a missing database stop the run with an error, and let the broken version expose the rest.
- **A failure for another reason.** A crash is not a counterexample. Put the rule's ID in each assertion message, and look for it in the output before you report a broken rule.
- **A starting state that cannot happen.** A test that builds records by hand can report a failure that the code could never produce.
- **Checking only the end.** When several people act, record what was true at the moment the change landed. The final state may hide a wrong step, or blame a right one.

## Calls to another system

The risky pattern is check, slow call, save. Replace the other system with a fake that counts requests. Run the action once for each request *n*, and let a second person act during request *n*. Then repeat it with each reply that the system can give: done, refused, "later", and no reply although the change was made. Never test against the live system.

## MySQL

- The default isolation level is REPEATABLE READ. In a transaction, a plain `SELECT` keeps showing the data from its first read, while `SELECT ... FOR UPDATE` and `UPDATE` see the latest. Code that is right on PostgreSQL may be wrong here.
- To see who is waiting for a row lock, read `performance_schema.data_lock_waits`.
- `GET_LOCK(name, seconds)` belongs to the connection, not the transaction. Release it on every path, and take care with connection pools.
- SQLite is not a stand-in for MySQL or PostgreSQL in overlap tests.

## Z3

`unsat` for the opposite of the rule means proven. `sat` gives a counterexample. `unknown` is inconclusive. Run the same check once with a fault in the formula, and make sure that it gives `sat`. Z3 integers have no size limit, so check overflow separately.

## TLC

TLC needs Java and `tla2tools.jar` from the [TLA+ releases](https://github.com/tlaplus/tlaplus/releases). Exit code 12 means that a safety rule was broken. Model each database call as its own step, and add steps for a crash and a lost reply. Increase the sizes until the run takes a few minutes, and state them.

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

With `fast-check` 5 and Node's own test runner:

```typescript
import * as fc from "fast-check";

// Without this, the assertion message is hidden and a counterexample looks inconclusive.
const options = { noDefaultPlugins: true, plugins: [fc.defaultReporter({ includeErrorInReport: true })] };

test("transfers preserve the total", async () => {
  await fc.assert(fc.property(fc.nat(10_000), fc.nat(10_000), fc.array(fc.integer({ min: 1, max: 5_000 })),
    (a, b, amounts) => {
      const end = amounts.reduce(transfer, { a, b });
      assert.equal(end.a + end.b, a + b, "FIN-001 broken");
    }), options);
});
```

**Keep the `await`.** In version 5.0.1 a failure arrives after `fc.assert` returns, so without `await` the test is reported as passed.

For requests that overlap in PostgreSQL, wrap the connection pool so that the first request pauses before one of its database calls. Let the second request run until it ends or waits for a lock, which `pg_blocking_pids` shows. Then let the first go on and check the rule. Repeat for every call that the first request makes, and once with no overlap. For overlap inside one process, use `fc.scheduler()`: wrap each read and write with `scheduleFunction`, start the calls, then `await s.waitIdle()`. It knows nothing about database locks.

Keep amounts as whole minor units. A JavaScript number is exact only up to `Number.MAX_SAFE_INTEGER`, so use `bigint` above that.

## Build pipeline

Run the tests with read-only access to the code, a throwaway database, made-up data and no production secrets. Test output is often kept with the build, which is another reason never to use real data.
