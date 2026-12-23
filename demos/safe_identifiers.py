"""Table and column names can't be %s parameters: compose them with psycopg.sql."""

import sys

import psycopg
from psycopg import sql

from fde_lab import config

table = sys.argv[1]

with psycopg.connect(config.DATABASE_URL) as conn:
    query = sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("app", table))
    print("SQL:", query.as_string(conn))
    print(conn.execute(query).fetchone())
