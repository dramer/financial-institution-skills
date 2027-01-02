"""Deliberately wrong transfers. The tests must fail on each one. Never use them."""
from transfer import TransferRefused


def _post(conn, key, source, destination, amount):
    for account, change in ((source, -amount), (destination, amount)):
        conn.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (change, account))
        conn.execute("INSERT INTO entries VALUES (%s, %s, %s)", (key, account, change))


def _claim(conn, key, source, destination, amount):
    """These parts are right, so that each version below has one fault only."""
    if amount <= 0 or source == destination:
        raise TransferRefused("bad request")
    claimed = conn.execute(
        "INSERT INTO transfers VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING RETURNING key",
        (key, source, destination, amount),
    ).fetchone()
    if not claimed and not _same(conn, key, source, destination, amount):
        raise TransferRefused("key was already used for a different transfer")
    return claimed


def _same(conn, key, *request):
    return conn.execute("SELECT source, destination, amount FROM transfers WHERE key = %s",
                        (key,)).fetchone() == request


def _check_balance(conn, source, amount, lock=""):
    balance, floor = conn.execute(
        f"SELECT balance, min_balance FROM accounts WHERE id = %s {lock}", (source,)
    ).fetchone()
    if balance - amount < floor:
        raise TransferRefused("not enough available balance")


def no_transaction(conn, key, source, destination, amount):
    """Each statement commits alone, so a failure can leave a debit with no credit."""
    if not _claim(conn, key, source, destination, amount):
        return "replayed"
    _check_balance(conn, source, amount)
    _post(conn, key, source, destination, amount)
    return "posted"


def late_key(conn, key, source, destination, amount):
    """Looks for the key, then posts, then saves the key. Two requests can both look first."""
    with conn.transaction():
        if conn.execute("SELECT 1 FROM transfers WHERE key = %s", (key,)).fetchone():
            if not _same(conn, key, source, destination, amount):
                raise TransferRefused("key was already used for a different transfer")
            return "replayed"
        _check_balance(conn, source, amount, "FOR UPDATE")
        _post(conn, key, source, destination, amount)
        _claim(conn, key, source, destination, amount)
    return "posted"


def no_lock(conn, key, source, destination, amount):
    """Reads the balance without a lock, so two requests can spend the same money."""
    with conn.transaction():
        if not _claim(conn, key, source, destination, amount):
            return "replayed"
        _check_balance(conn, source, amount)
        _post(conn, key, source, destination, amount)
    return "posted"
