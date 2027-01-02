"""Internal transfer between two accounts in one PostgreSQL database."""


class TransferRefused(Exception):
    """The transfer was not posted, and nothing was saved."""


def transfer(conn, key, source, destination, amount):
    """Post a transfer once for each key. Return "posted" or "replayed".

    `conn` is a psycopg connection in autocommit mode, so that the block below is a
    real transaction. A refused transfer does not use up its key.
    """
    if type(amount) is not int or amount <= 0:
        raise TransferRefused("amount must be a whole number of minor units above zero")
    if source == destination:
        raise TransferRefused("accounts must be different")

    with conn.transaction():
        # Claim the key first. A second request with it waits here for the first to end.
        claimed = conn.execute(
            "INSERT INTO transfers (key, source, destination, amount) VALUES (%s, %s, %s, %s) "
            "ON CONFLICT (key) DO NOTHING RETURNING key",
            (key, source, destination, amount),
        ).fetchone()
        if claimed is None:
            earlier = conn.execute(
                "SELECT source, destination, amount FROM transfers WHERE key = %s", (key,)
            ).fetchone()
            if earlier != (source, destination, amount):
                raise TransferRefused("key was already used for a different transfer")
            return "replayed"

        # Lock both accounts before reading balances, always in the same order.
        accounts = {
            row[0]: row[1:]
            for row in conn.execute(
                "SELECT id, currency, balance, min_balance FROM accounts "
                "WHERE id = ANY(%s) ORDER BY id FOR UPDATE",
                ([source, destination],),
            )
        }
        if len(accounts) != 2:
            raise TransferRefused("account not found")
        currency, balance, min_balance = accounts[source]
        if accounts[destination][0] != currency:
            raise TransferRefused("accounts use different currencies")
        if balance - amount < min_balance:
            raise TransferRefused("not enough available balance")

        for account, change in ((source, -amount), (destination, amount)):
            conn.execute("UPDATE accounts SET balance = balance + %s WHERE id = %s", (change, account))
            conn.execute(
                "INSERT INTO entries (transfer_key, account_id, amount) VALUES (%s, %s, %s)",
                (key, account, change),
            )
    return "posted"
