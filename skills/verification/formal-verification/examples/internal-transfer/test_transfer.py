"""Tests that run the real transfer code against a real database."""
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor

import psycopg
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from transfer import TransferRefused

ACCOUNTS = ("A", "B", "C")
WORKERS = 6


def reset(db, **balances):
    db.execute("TRUNCATE entries, transfers, accounts")
    for account, balance in balances.items():
        db.execute("INSERT INTO accounts VALUES (%s, 'USD', %s)", (account, balance))


def balances(db):
    return dict(db.execute("SELECT id, balance FROM accounts"))


def postings(db, key):
    return db.execute("SELECT count(*) FROM entries WHERE transfer_key = %s AND amount < 0", (key,)).fetchone()[0]


def attempt(transfer, conn, *request):
    try:
        return transfer(conn, *request)
    except TransferRefused:
        return "refused"


def all_at_once(db, connect, transfer, requests):
    """Hold the account rows until every request is waiting on a lock, then let go.

    This forces the overlap that causes the bug, rather than hoping for it.
    """
    barrier = threading.Barrier(len(requests) + 1)

    def work(request):
        with connect() as conn:
            pids.append(conn.info.backend_pid)
            barrier.wait(20)
            return attempt(transfer, conn, *request)

    pids = []
    with ThreadPoolExecutor(len(requests)) as pool, connect() as holder:
        with holder.transaction():
            holder.execute("SELECT 1 FROM accounts FOR UPDATE")
            running = [pool.submit(work, request) for request in requests]
            barrier.wait(20)
            deadline = time.monotonic() + 20
            while True:
                waiting = db.execute(
                    "SELECT count(*) FROM pg_stat_activity WHERE pid = ANY(%s) "
                    "AND wait_event_type = 'Lock'", (pids,)).fetchone()[0]
                if waiting == len(requests):
                    break
                if time.monotonic() > deadline:
                    raise TimeoutError(f"only {waiting} of {len(requests)} requests overlapped")
                time.sleep(0.01)
        return [job.result(20) for job in running]


requests = st.lists(
    st.tuples(st.sampled_from("12345"), st.sampled_from(ACCOUNTS), st.sampled_from(ACCOUNTS),
              st.integers(min_value=-5, max_value=150)),
    max_size=12)
opening = st.fixed_dictionaries({account: st.integers(0, 200) for account in ACCOUNTS})


# FIN-001: conservation

@settings(max_examples=150, deadline=None)
@given(start=opening, requests=requests)
def test_conservation_over_many_transfers(db, transfer, start, requests):
    reset(db, **start)
    expected, used = dict(start), {}
    for key, source, destination, amount in requests:
        request = (source, destination, amount)
        if amount <= 0 or source == destination:
            result = "refused"
        elif key in used:
            result = "replayed" if used[key] == request else "refused"
        elif expected[source] < amount:
            result = "refused"
        else:
            result = "posted"
            used[key] = request
            expected[source] -= amount
            expected[destination] += amount
        assert attempt(transfer, db, key, *request) == result, "FIN-001 broken: wrong result"
    now = balances(db)
    assert sum(now.values()) == sum(start.values()), "FIN-001 broken: money appeared or vanished"
    assert now == expected, "FIN-001 broken: a balance is wrong"
    ledger = dict(db.execute("SELECT account_id, sum(amount)::bigint FROM entries GROUP BY 1"))
    assert all(now[a] == start[a] + ledger.get(a, 0) for a in ACCOUNTS), \
        "FIN-001 broken: entries do not explain the balances"


def test_conservation_when_the_credit_fails(db, transfer):
    reset(db, A=100, B=0)
    db.execute("""
        CREATE OR REPLACE FUNCTION refuse_credit() RETURNS trigger LANGUAGE plpgsql
        AS $$ BEGIN RAISE EXCEPTION 'made-up failure'; END $$;
        CREATE TRIGGER refuse_credit BEFORE UPDATE ON accounts FOR EACH ROW
        WHEN (NEW.balance > OLD.balance) EXECUTE FUNCTION refuse_credit()""")
    try:
        with pytest.raises(psycopg.errors.RaiseException):
            transfer(db, "k", "A", "B", 40)
    finally:
        db.execute("DROP TRIGGER refuse_credit ON accounts")
    assert balances(db) == {"A": 100, "B": 0}, "FIN-001 broken: a debit was kept without its credit"
    assert transfer(db, "k", "A", "B", 40) == "posted", "FIN-001 broken: a safe retry did not post"


# FIN-002: one posting for each key

def test_retry_after_a_lost_reply(db, connect, transfer):
    reset(db, A=100, B=0)
    with connect() as first:
        transfer(first, "k", "A", "B", 40)
    with connect() as second:
        assert transfer(second, "k", "A", "B", 40) == "replayed"
    assert postings(db, "k") == 1, "FIN-002 broken: a retry posted again"


def test_key_cannot_be_reused_for_another_transfer(db, transfer):
    reset(db, A=100, B=0)
    transfer(db, "k", "A", "B", 40)
    assert attempt(transfer, db, "k", "A", "B", 41) == "refused", "FIN-002 broken: a changed request was accepted"


def test_retries_that_arrive_together(db, connect, transfer):
    reset(db, A=1000, B=0)
    results = all_at_once(db, connect, transfer, [("k", "A", "B", 40)] * WORKERS)
    assert postings(db, "k") == 1, f"FIN-002 broken: one key was posted {postings(db, 'k')} times"
    assert sorted(results) == ["posted"] + ["replayed"] * (WORKERS - 1), "FIN-002 broken: wrong results"


# CON-001: the balance limit

@pytest.mark.parametrize("affordable", [1, 3, WORKERS])
def test_limit_when_transfers_arrive_together(db, connect, transfer, affordable):
    reset(db, A=40 * affordable, B=0)
    results = all_at_once(db, connect, transfer,
                          [(uuid.uuid4().hex, "A", "B", 40) for _ in range(WORKERS)])
    left = balances(db)["A"]
    assert left >= 0, f"CON-001 broken: the balance limit was passed, balance is {left}"
    assert results.count("posted") == affordable, "CON-001 broken: wrong number of transfers posted"


def test_opposite_transfers_do_not_block_each_other(db, connect, transfer):
    reset(db, A=400, B=400)
    pairs = [("A", "B"), ("B", "A")] * (WORKERS // 2)
    results = all_at_once(db, connect, transfer, [(uuid.uuid4().hex, *pair, 10) for pair in pairs])
    assert results == ["posted"] * WORKERS, "CON-001 broken: opposite transfers failed"
    assert sum(balances(db).values()) == 800, "CON-001 broken: money appeared or vanished"
