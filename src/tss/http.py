"""HTTP helpers with an on-disk JSON cache, so repeated runs are fast and reproducible."""
from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path

import requests

CACHE_DIR = Path(os.environ.get("TSS_CACHE", Path.cwd() / ".cache"))
SESSION = requests.Session()
SESSION.headers["User-Agent"] = "target-safety-scoring/0.1 (research prototype)"


def _key(method: str, url: str, payload) -> Path:
    h = hashlib.sha1(json.dumps([method, url, payload], sort_keys=True).encode()).hexdigest()
    return CACHE_DIR / f"{h}.json"


def fetch_json(url: str, *, params: dict | None = None, json_body: dict | None = None,
               retries: int = 3, ok_status=(200,), empty_on=(404,)) -> dict:
    """GET (or POST when json_body is given) with caching and simple retry.

    Status codes in `empty_on` return {} (e.g. openFDA answers 404 when nothing matches).
    """
    method = "POST" if json_body is not None else "GET"
    path = _key(method, url, {"params": params, "body": json_body})
    if path.exists():
        return json.loads(path.read_text())
    last = None
    for attempt in range(retries):
        try:
            r = SESSION.request(method, url, params=params, json=json_body, timeout=60)
            if r.status_code in empty_on:
                data = {}
            elif r.status_code == 429 or r.status_code >= 500:
                last = RuntimeError(f"{r.status_code} from {url}")
                time.sleep(2 * (attempt + 1))
                continue
            else:
                r.raise_for_status()
                data = r.json()
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data))
            return data
        except requests.RequestException as e:  # network hiccup
            last = e
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed: {url}: {last}")
