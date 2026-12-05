import argparse
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

from ingestion import ingest_tmdb

CREDITS_DIR = Path("data/raw_credits")
BATCH_SIZE = 500

def load_credit_ids(credits_dir: Path) -> set[int]:
    known = set()
    for file in credits_dir.glob("*.jsonl"):
        with file.open(encoding="utf-8") as f:
            for line in f:
                known.add(json.loads(line)["movie_id"])
    return known

def ids_to_fetch(movies_dir: Path, credits_dir: Path) -> list[int]:
    movie_ids = ingest_tmdb.load_known_ids(movies_dir)
    done = load_credit_ids(credits_dir)
    return sorted(movie_ids - done)

def fetch_credits(movie_id: int, api_key: str) -> dict:
    try:
        data = ingest_tmdb.get(
            f"/movie/{movie_id}",
            {"append_to_response": "credits,keywords", "language": "en-US"},
            api_key,
        )
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            return {"movie_id": movie_id, "credits": {}, "keywords": {}, "not_found": True}
        raise
    return {
        "movie_id": movie_id,
        "credits": data.get("credits", {}),
        "keywords": data.get("keywords", {}),
    }

def write_batch(ids: list[int], api_key: str, run_id: str, batch_number: int) -> Path:
    ingested_at = datetime.now(UTC).isoformat()
    out = CREDITS_DIR / f"credits_{run_id}_{batch_number:04d}.jsonl"
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for movie_id in ids:
            record = {"ingested_at": ingested_at, **fetch_credits(movie_id, api_key)}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            time.sleep(0.05)
    tmp.rename(out)
    print(f"[ok] {out.name} : {len(ids)} films")
    return out

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, help="Nombre max de films (test)")
    args = parser.parse_args()

    api_key = os.environ.get("TMDB_API_KEY")
    if not api_key:
        sys.exit("Variable d'environnement TMDB_API_KEY manquante")

    CREDITS_DIR.mkdir(parents=True, exist_ok=True)
    ids = ids_to_fetch(ingest_tmdb.RAW_DIR, CREDITS_DIR)
    if args.limit:
        ids = ids[: args.limit]
    print(f"{len(ids)} films sans casting")

    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    for batch_number, start in enumerate(range(0, len(ids), BATCH_SIZE), start=1):
        write_batch(ids[start : start + BATCH_SIZE], api_key, run_id, batch_number)


if __name__ == "__main__":
    main()