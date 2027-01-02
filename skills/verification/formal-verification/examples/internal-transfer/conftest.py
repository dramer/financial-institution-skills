"""Connects the tests to a throwaway PostgreSQL database."""
import importlib
import os
import uuid
from pathlib import Path

import psycopg
import pytest
from psycopg import conninfo, sql

URL = os.environ.get("VERIFY_DATABASE_URL", "")


@pytest.fixture(scope="session")
def connect():
    # A missing database must not look like a passed or a failed rule, so stop with
    # exit code 4, which the registry treats as inconclusive.
    if not URL:
        pytest.exit("VERIFY_DATABASE_URL is not set", returncode=4)
    if "test" not in (conninfo.conninfo_to_dict(URL).get("dbname") or ""):
        pytest.exit("Use a database with 'test' in its name", returncode=4)
    schema = f"verify_{uuid.uuid4().hex[:12]}"

    def open_connection():
        return psycopg.connect(URL, autocommit=True, options=f"-c search_path={schema}")

    try:
        admin = open_connection()
    except psycopg.Error as error:
        pytest.exit(f"Cannot reach the test database: {error}", returncode=4)
    admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
    admin.execute((Path(__file__).parent / "schema.sql").read_text())
    yield open_connection
    admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
    admin.close()


@pytest.fixture(scope="session")
def db(connect):
    with connect() as conn:
        yield conn


@pytest.fixture(scope="session")
def transfer():
    """The real function, or the broken one named in TRANSFER_UNDER_TEST."""
    name = os.environ.get("TRANSFER_UNDER_TEST", "transfer:transfer")
    module, function = name.split(":")
    return getattr(importlib.import_module(module), function)
