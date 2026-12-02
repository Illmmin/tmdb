import json

import duckdb

from ingestion import load_raw


def write_jsonl(path, ids):
    lines = [
        json.dumps({"ingested_at": "2026-01-01T00:00:00+00:00", "payload": {"id": i}})
        for i in ids
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_load_raw_is_incremental(monkeypatch, tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    db = tmp_path / "warehouse.duckdb"
    monkeypatch.setattr(load_raw, "RAW_DIR", raw)
    monkeypatch.setattr(load_raw, "DB_PATH", db)

    write_jsonl(raw / "a.jsonl", [1, 2])
    load_raw.main()
    load_raw.main()  # relance : aucun doublon
    write_jsonl(raw / "b.jsonl", [3])
    load_raw.main()

    con = duckdb.connect(str(db))
    assert con.execute("SELECT count(*) FROM raw.movies").fetchone()[0] == 3