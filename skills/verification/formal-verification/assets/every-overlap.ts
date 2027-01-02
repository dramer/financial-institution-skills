// Finds bugs that appear only when two requests overlap. For PostgreSQL with `pg`.
// Copy it into the project's tests. It needs a throwaway database.
import type { Pool } from "pg";

type Request = (pool: Pool) => Promise<unknown>;

/**
 * Runs two requests once for every point where the first can be interrupted: before its
 * 1st database call, its 2nd, and so on. At that point the second request runs until it
 * ends or waits for a lock. Then the first goes on. The last round has no overlap.
 *
 * `setup` resets the data and returns the two requests. They must use the pool they are given.
 * `check` asserts the rule after each round. Put `when` in the message.
 * A request may fail, so that a refusal is allowed. Errors are passed to `check`.
 * Create `pool` with its own `application_name`, and give it here as `name`.
 */
export async function everyOverlap(
  pool: Pool,
  name: string,
  setup: () => Promise<[first: Request, second: Request]>,
  check: (when: string, results: PromiseSettledResult<unknown>[]) => Promise<void>,
) {
  for (let stop = 1; ; stop++) {
    const [first, second] = await setup();
    let calls = 0;
    let arrive!: () => void, resume!: () => void;
    const arrived = new Promise<void>((done) => (arrive = done));
    const resumed = new Promise<void>((done) => (resume = done));
    const call = async (target: any, args: any[]) => {
      if (++calls === stop) { arrive(); await resumed; }
      return target.query(...args);
    };
    const paused = {
      query: (...args: any[]) => call(pool, args),
      connect: async () => {
        const client = await pool.connect();
        return { query: (...args: any[]) => call(client, args), release: (error?: Error) => client.release(error) };
      },
    } as unknown as Pool;

    const a = first(paused);
    const interrupted = await Promise.race([arrived.then(() => true), a.then(() => false, () => false)]);
    let ended = false;
    const b = second(pool).finally(() => (ended = true));
    b.catch(() => {});
    const deadline = Date.now() + 10_000;
    while (!ended) {
      const { rows } = await pool.query(
        "SELECT 1 FROM pg_stat_activity WHERE application_name = $1 AND cardinality(pg_blocking_pids(pid)) > 0", [name]);
      if (rows.length) break;
      if (Date.now() > deadline) throw new Error("the second request neither ended nor waited for a lock");
      await new Promise((done) => setTimeout(done, 5));
    }
    resume();
    const results = await Promise.allSettled([a, b]);
    if (!interrupted && stop === 1) throw new Error("the first request made no database call");
    await check(interrupted ? `second request ran before database call ${stop} of the first` : "no overlap", results);
    if (!interrupted) return;
  }
}
