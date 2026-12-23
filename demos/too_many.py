"""Every connection costs the server memory, so Postgres caps them."""

import psycopg

from fde_lab import config

conns = []
try:
    while True:
        conns.append(psycopg.connect(config.DATABASE_URL))
except psycopg.OperationalError as err:
    print(f"opened {len(conns)} connections, then:", str(err).split("FATAL:")[-1].strip())
print("max_connections =", conns[0].execute("SHOW max_connections").fetchone()[0])
for c in conns:
    c.close()
