"""Europe PMC REST: literature hit counts and abstracts for target x organ-toxicity queries."""
from __future__ import annotations

from .http import fetch_json

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"


def search(query: str, page_size: int = 5, with_abstracts: bool = False) -> tuple[int, list[dict]]:
    params = {"query": query, "format": "json", "pageSize": page_size,
              "resultType": "core" if with_abstracts else "lite", "sort": "CITED desc"}
    d = fetch_json(EPMC, params=params)
    hits = []
    for r in d.get("resultList", {}).get("result", []):
        hits.append({"pmid": r.get("pmid"), "title": r.get("title"), "year": r.get("pubYear"),
                     "journal": r.get("journalTitle") or (r.get("journalInfo") or {}).get("journal", {}).get("title"),
                     "abstract": r.get("abstractText", "")})
    return int(d.get("hitCount", 0)), hits
