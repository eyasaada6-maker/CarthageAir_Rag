
import sqlite3

BASE = "data/carthage_air.sqlite"

con = sqlite3.connect(f"file:{BASE}?mode=ro", uri=True)

tables = con.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
""").fetchall()

print("TABLES DISPONIBLES :")

for (table,) in tables:
    print(f"\n--- {table} ---")

    colonnes = con.execute(
        f"PRAGMA table_info({table})"
    ).fetchall()

    for colonne in colonnes:
        print(colonne[1], colonne[2])

con.close()
