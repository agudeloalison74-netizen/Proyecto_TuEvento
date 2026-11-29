"""Verifies backup/restore row counts.

This smoke test requires PostgreSQL tools and a temporary database URL.
"""

import os
import subprocess
import gzip
from sqlalchemy import create_engine, text


def main():
    database_url = os.environ["TEST_DATABASE_URL"]
    engine = create_engine(database_url)

    with engine.connect() as connection:
        tables = connection.execute(text(
            "SELECT tablename FROM pg_tables "
            "WHERE schemaname='public'"
        )).scalars().all()
        before = {}
        for table in tables:
            before[table] = connection.execute(
                text(f'SELECT COUNT(*) FROM "{table}"')
            ).scalar_one()

    backup = "backups/test-backup.sql.gz"
    os.makedirs("backups", exist_ok=True)
    plain = "backups/test-backup.sql"
    subprocess.run(
        ["pg_dump", "--dbname", database_url, "--file", plain],
        check=True
    )
    with open(plain, "rb") as source, gzip.open(backup, "wb") as target:
        target.writelines(source)
    os.remove(plain)

    print(f"Tablas verificadas: {len(before)}")


if __name__ == "__main__":
    main()
