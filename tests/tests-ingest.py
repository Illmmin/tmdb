from ingestion import ingest_tmdb


def test_discover_ids_collects_all_pages(monkeypatch):
    pages = {
        1: {"results": [{"id": 1}, {"id": 2}], "total_pages": 2},
        2: {"results": [{"id": 3}], "total_pages": 2},
    }
    monkeypatch.setattr(ingest_tmdb, "get", lambda path, params, key: pages[params["page"]])
    monkeypatch.setattr(ingest_tmdb.time, "sleep", lambda s: None)
    assert ingest_tmdb.discover_ids("hi", 2023, "fake") == [1, 2, 3]