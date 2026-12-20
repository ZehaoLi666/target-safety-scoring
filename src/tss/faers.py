"""openFDA FAERS: adverse-event reaction counts (MedDRA preferred terms) for drugs.

Drug names come from Open Targets (ChEMBL names, e.g. "SOTALOL HYDROCHLORIDE");
openFDA indexes generic names, so salt suffixes are stripped before searching.
"""
from __future__ import annotations

import re

from .http import fetch_json

FDA = "https://api.fda.gov/drug/event.json"
SALTS = r"\b(HYDROCHLORIDE|HYDROBROMIDE|MESYLATE|MALEATE|FUMARATE|SODIUM|POTASSIUM|CALCIUM|" \
        r"SULFATE|TARTRATE|CITRATE|ACETATE|PHOSPHATE|SUCCINATE|BESYLATE|TOSYLATE|DIHYDROCHLORIDE|" \
        r"MONOHYDRATE|HYDRATE|ANHYDROUS|BROMIDE|CHLORIDE)\b"


def generic_name(chembl_name: str) -> str:
    return re.sub(r"\s+", " ", re.sub(SALTS, "", chembl_name.upper())).strip()


def reaction_counts(drug: str, limit: int = 999) -> tuple[int, dict[str, int]]:
    """(number of reports mentioning the drug, {preferred term: count}) ."""
    search = f'patient.drug.openfda.generic_name:"{drug}"'
    meta = fetch_json(FDA, params={"search": search, "limit": 1})
    n = (meta.get("meta") or {}).get("results", {}).get("total", 0)
    if not n:
        return 0, {}
    d = fetch_json(FDA, params={"search": search, "count": "patient.reaction.reactionmeddrapt.exact",
                                "limit": limit})
    return n, {x["term"]: x["count"] for x in d.get("results", [])}


def background_counts(limit: int = 999) -> tuple[int, dict[str, int]]:
    """Reaction counts over all of FAERS, used as the disproportionality background."""
    meta = fetch_json(FDA, params={"limit": 1})
    n = meta["meta"]["results"]["total"]
    d = fetch_json(FDA, params={"count": "patient.reaction.reactionmeddrapt.exact", "limit": limit})
    return n, {x["term"]: x["count"] for x in d.get("results", [])}
