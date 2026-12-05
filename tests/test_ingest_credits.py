import json

import requests

from ingestion import ingest_credits, ingest_tmdb


def write_movies(path, ids):
    lines = [json.dumps({"ingested_at": "x", "payload": {"id": i}}) for i in ids]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def test_ids_to_fetch_excludes_films_with_credits(tmp_path):
    movies = tmp_path / "movies"
    credits = tmp_path / "credits"
    movies.mkdir()
    credits.mkdir()
    write_movies(movies / "a.jsonl", [1, 2, 3])
    done = json.dumps({"movie_id": 2})
    (credits / "c.jsonl").write_text(done + "\n", encoding="utf-8")

    assert ingest_credits.ids_to_fetch(movies, credits) == [1, 3]


def test_write_batch_writes_one_line_per_film(monkeypatch, tmp_path):
    monkeypatch.setattr(ingest_credits, "CREDITS_DIR", tmp_path)
    monkeypatch.setattr(ingest_credits.time, "sleep", lambda s: None)
    fake = {"credits": {"cast": [], "crew": []}, "keywords": {"keywords": []}}
    monkeypatch.setattr(ingest_tmdb, "get", lambda path, params, key: fake)

    out = ingest_credits.write_batch([10, 11], "key", "run1", 1)

    lines = out.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["movie_id"] for line in lines] == [10, 11]
    assert not list(tmp_path.glob("*.tmp"))

def test_fetch_credits_marks_deleted_film_as_not_found(monkeypatch):
    def fake_get(path, params, key):
        response = requests.Response()
        response.status_code = 404
        raise requests.HTTPError("HTTP 404", response=response)

    monkeypatch.setattr(ingest_tmdb, "get", fake_get)

    result = ingest_credits.fetch_credits(5, "key")

    assert result["movie_id"] == 5
    assert result["not_found"] is True