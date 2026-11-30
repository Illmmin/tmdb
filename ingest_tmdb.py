import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

BASE_URL = "https://api.themoviedb.org/3"
RAW_DIR = Path("data/raw")
# hi = hindi, ta = tamoul, te = telugu, ml = malayalam, kn = kannada, bn = bengali, mr = marathi
DEFAULT_LANGUAGES = ["hi", "ta", "te", "ml", "kn", "bn", "mr"]


def get(path: str, params: dict, api_key: str, retries: int = 5) -> dict:
    params = {**params, "api_key": api_key}
    for attempt in range(retries):
        resp = requests.get(f"{BASE_URL}{path}", params=params, timeout=30)
        if resp.status_code == 200:
            return resp.json()
        if resp.status_code in (429, 500, 502, 503, 504):
            time.sleep(2 ** attempt)
            continue
        resp.raise_for_status()
    raise RuntimeError(f"Échec après {retries} essais : {path} {params.get('page')}")


def discover_ids(language: str, year: int, api_key: str) -> list[int]:
    """Liste les ids de films pour une langue et une année (l'API limite à 500 pages par requête)."""
    ids, page = [], 1
    while True:
        data = get(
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
        ids += [m["id"] for m in data["results"]]
        if page >= min(data["total_pages"], 500):
            return ids
        page += 1
        time.sleep(0.05)


def ingest(language: str, year: int, api_key: str) -> None:
    out = RAW_DIR / f"movies_{language}_{year}.jsonl"
    if out.exists():  
        print(f"[skip] {out}")
        return
    ids = discover_ids(language, year, api_key)
    ingested_at = datetime.now(timezone.utc).isoformat()
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        for movie_id in ids:
            detail = get(f"/movie/{movie_id}", {"language": "en-US"}, api_key)
            f.write(json.dumps({"ingested_at": ingested_at, "payload": detail}, ensure_ascii=False) + "\n")
            time.sleep(0.05)
    tmp.rename(out) 
    print(f"[ok] {out} : {len(ids)} films")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--years", type=int, nargs="+", required=True)
    parser.add_argument("--languages", nargs="+", default=DEFAULT_LANGUAGES)
    args = parser.parse_args()

    api_key = os.environ.get("TMDB_API_KEY")
    if not api_key:
        sys.exit("Variable d'environnement TMDB_API_KEY manquante")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for language in args.languages:
        for year in args.years:
            ingest(language, year, api_key)


if __name__ == "__main__":
    main()