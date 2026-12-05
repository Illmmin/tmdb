import argparse
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import requests

BASE_URL = "https://api.themoviedb.org/3"
RAW_DIR = Path("data/raw")
DEFAULT_LANGUAGES = ["hi","ta","te","ml","kn","bn","mr"]

def get(path: str, params: dict, api_key: str, retries: int = 5) -> dict:
    params = {**params, "api_key":api_key}
    for attempt in range(retries):
        resp = requests.get(f"{BASE_URL}{path}", params = params, timeout=30)
        if resp.status_code == 200 : 
            return resp.json()
        if resp.status_code in (429, 500, 502, 503, 504):
            time.sleep(2**attempt)
            continue
        raise requests.HTTPError(f"HTTP {resp.status_code} sur {path}", response=resp)
    raise RuntimeError(f"Echec après {retries} essais : {path}")

def discover_ids(language: str, year: int, api_key: str) -> list[int]:
    ids, page = [], 1
    while True:
        data = get (
            "/discover/movie",
            {
                "with_original_language": language,
                "with_origin_country": "IN",
                "primary_release_year": year,
                "include_adult": "false",
                "sort_by": "popularity.desc",
                "page": page,
            },
            api_key,
        )
        ids += [movie["id"] for movie in data["results"]]
        if page >= min(data["total_pages"], 500):
            return list(dict.fromkeys(ids))
        page += 1
        time.sleep(0.05)

def load_known_ids(raw_dir: Path) -> set[int]:
    known = set()
    for file in raw_dir.glob("*.jsonl"):
        with file.open(encoding="utf_8") as f:
            for line in f:
                known.add(json.loads(line)["payload"]["id"])
    return known

def ingest(
    language: str, year :int, api_key: str, known_ids: set[int], run_id: str
) -> int:
    new_ids = [i for i in discover_ids(language, year, api_key) if i not in known_ids]
    if not new_ids:
        print(f"[rien de nouveau] {language} {year}")
        return 0

    ingested_at = datetime.now(UTC).isoformat()
    out = RAW_DIR / f"movies_{language}_{year}_{run_id}.jsonl"
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for movie_id in new_ids:
            detail = get(f"/movie/{movie_id}", {"language": "en-US"}, api_key)
            record = {"ingested_at": ingested_at, "payload": detail}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            time.sleep(0.05)
    tmp.rename(out)
    known_ids.update(new_ids)
    print(f"[ok] {out.name} : {len(new_ids)} nouveaux films")
    return len(new_ids)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=int, nargs="+", required=True)
    parser.add_argument("--languages", nargs="+", default=DEFAULT_LANGUAGES)
    args = parser.parse_args()

    api_key = os.environ.get("TMDB_API_KEY")
    if not api_key:
        sys.exit("Variable d'environnement TMDB_API_KEY manquante")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    known_ids = load_known_ids(RAW_DIR)
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    print(f"{len(known_ids)} films déjà connus")

    total = 0
    for language in args.languages:
        for year in args.years:
            total += ingest(language, year, api_key, known_ids, run_id)
    print(f"Terminé : {total} nouveaux films au total (run {run_id})")


if __name__ == "__main__":
    main()