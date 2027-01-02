-- Amounts are whole minor units, such as cents.
CREATE TABLE accounts (
    id text PRIMARY KEY,
    currency char(3) NOT NULL,
    balance bigint NOT NULL,
    min_balance bigint NOT NULL DEFAULT 0  -- below zero when credit is allowed
);

-- No foreign key to accounts here. It would take a shared lock on both accounts
-- before transfer() locks them for update, and two transfers could deadlock.
CREATE TABLE transfers (
    key text PRIMARY KEY,
    source text NOT NULL,
    destination text NOT NULL,
    amount bigint NOT NULL CHECK (amount > 0)
);

CREATE TABLE entries (
    transfer_key text NOT NULL,
    account_id text NOT NULL REFERENCES accounts (id),
    amount bigint NOT NULL
);
