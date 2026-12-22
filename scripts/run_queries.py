import sqlite3
from pathlib import Path

db_path = Path("data/db/bluestock_mf.db")
sql_path = Path("sql/queries.sql")

if not db_path.exists():
    raise FileNotFoundError("Database file not found.")

sql_text = sql_path.read_text(encoding="utf-8-sig")
queries = [
    query.strip()
    for query in sql_text.split(";")
    if query.strip()
]

connection = sqlite3.connect(db_path)
connection.execute("PRAGMA foreign_keys=ON")

try:
    print(f"Found {len(queries)} SQL queries.\n")

    for i, query in enumerate(queries, start=1):
        lines = [
            line for line in query.splitlines()
            if not line.strip().startswith("--")
        ]
        clean_query = "\n".join(lines).strip()

        if not clean_query:
            continue

        print("=" * 65)
        print(f"QUERY {i}")
        print("=" * 65)

        cursor = connection.execute(clean_query)
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()

        print(" | ".join(columns))
        print("-" * 65)

        for row in rows[:15]:
            print(" | ".join(str(value) for value in row))

        print(f"\nRows returned: {len(rows)}")
        if len(rows) > 15:
            print("(Showing first 15 rows.)")
        print()

finally:
    connection.close()

print("ALL SQL QUERIES EXECUTED.")

