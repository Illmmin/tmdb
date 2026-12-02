import json

from ingestion import ingest_tmdb


def test_discover_ids_collects_all_pages(monkeypatch):
    pages = {
        1: {"results": [{"id": 1}, {"id": 2}], "total_pages": 2},
        2: {"results": [{"id": 3}], "total_pages": 2},
    }
    monkeypatch.setattr(ingest_tmdb, "get", lambda path, params, key: pages[params["page"]])
    monkeypatch.setattr(ingest_tmdb.time, "sleep", lambda s: None)
    assert ingest_tmdb.discover_ids("hi", 2023, "fake") == [1, 2, 3]


def test_load_known_ids_ignores_tmp_files(tmp_path):
    ok = json.dumps({"ingested_at": "2026-01-01", "payload": {"id": 42}})
    partial = json.dumps({"ingested_at": "2026-01-01", "payload": {"id": 99}})
    (tmp_path / "a.jsonl").write_text(ok + "\n", encoding="utf-8")
    (tmp_path / "b.tmp").write_text(partial + "\n", encoding="utf-8")
    assert ingest_tmdb.load_known_ids(tmp_path) == {42}


def test_ingest_downloads_only_new_films(monkeypatch, tmp_path):
    monkeypatch.setattr(ingest_tmdb, "RAW_DIR", tmp_path)
    monkeypatch.setattr(ingest_tmdb, "discover_ids", lambda lang, year, key: [1, 2, 3])
    monkeypatch.setattr(ingest_tmdb, "get", lambda path, params, key: {"id": int(path.split("/")[-1])})
    monkeypatch.setattr(ingest_tmdb.time, "sleep", lambda s: None)

    added = ingest_tmdb.ingest("hi", 2023, "fake", {1, 2}, "run1")

    assert added == 1
    lines = (tmp_path / "movies_hi_2023_run1.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["payload"]["id"] for line in lines] == [3]

def test_discover_ids_removes_duplicates_across_pages(monkeypatch):
    pages = {
        1: {"results": [{"id": 1}, {"id": 2}], "total_pages": 2},
        2: {"results": [{"id": 2}, {"id": 3}], "total_pages": 2},
    }
    monkeypatch.setattr(ingest_tmdb, "get", lambda path, params, key: pages[params["page"]])
    monkeypatch.setattr(ingest_tmdb.time, "sleep", lambda s: None)
    assert ingest_tmdb.discover_ids("hi", 2025, "fake") == [1, 2, 3]