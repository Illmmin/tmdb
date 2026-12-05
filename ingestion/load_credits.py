from pathlib import Path

import duckdb

from ingestion import load_raw

CREDITS_DIR = Path("data/raw_credits")


def connect() -> duckdb.DuckDBPyConnection:
    con = load_raw.connect()
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS raw.movie_credits (
            ingested_at TIMESTAMPTZ,
            source_file VARCHAR,
            movie_id BIGINT,
            credits JSON,
            keywords JSON,
            not_found BOOLEAN
        )
        """
    )
    return con


def loaded_files(con: duckdb.DuckDBPyConnection) -> set[str]:
    rows = con.execute("SELECT DISTINCT source_file FROM raw.movie_credits").fetchall()
    return {row[0] for row in rows}


def load_file(con: duckdb.DuckDBPyConnection, file: Path) -> int:
    return con.execute(
        """
        INSERT INTO raw.movie_credits
        SELECT
            CAST(json->>'ingested_at' AS TIMESTAMPTZ),
            ?,
            CAST(json->>'movie_id' AS BIGINT),
            json->'credits',
            json->'keywords',
            coalesce(CAST(json->>'not_found' AS BOOLEAN), false)
        FROM read_ndjson_objects(?)
        """,
        [file.name, str(file)],
    ).fetchone()[0]


def main() -> None:
    con = connect()
    already_loaded = loaded_files(con)
    total = 0
    for file in sorted(CREDITS_DIR.glob("*.jsonl")):
        if file.name in already_loaded:
            continue
        count = load_file(con, file)
        print(f"[ok] {file.name} : {count} lignes")
        total += count
    print(f"Terminé : {total} lignes chargées")
    con.close()


if __name__ == "__main__":
    main()