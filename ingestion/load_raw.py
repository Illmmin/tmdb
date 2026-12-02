from pathlib import Path

import duckdb

RAW_DIR = Path("data/raw")
DB_PATH = Path("data/warehouse.duckdb")

def connect() -> duckdb.DuckDBPyConnection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH))
    con.execute("CREATE SCHEMA IF NOT EXISTS raw")
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS raw.movies (
            ingested_at TIMESTAMPTZ,
            source_file VARCHAR,
            payload JSON
        )
        """
    )
    return con

def loaded_files(con: duckdb.DuckDBPyConnection) -> set[str]:
    rows = con.execute("SELECT DISTINCT source_file FROM raw.movies").fetchall()
    return {row[0] for row in rows}

def load_file(con: duckdb.DuckDBPyConnection, file: Path) -> int:
    return con.execute(
        """
        INSERT INTO raw.movies
        SELECT
            CAST(json->>'ingested_at' AS TIMESTAMPTZ),
            ?,
            json->'payload'
        FROM read_ndjson_objects(?)
        """,
        [file.name, str(file)],
    ).fetchone()[0]

def main() -> None:
    con = connect()
    already_loaded = loaded_files(con)
    total = 0
    for file in sorted(RAW_DIR.glob("*.jsonl")):
        if file.name in already_loaded:
            continue
        count = load_file(con, file)
        print(f"[ok] {file.name} : {count} lignes")
        total += count
    print(f"Terminé : {total} lignes chargées")
    con.close()


if __name__ == "__main__":
    main()