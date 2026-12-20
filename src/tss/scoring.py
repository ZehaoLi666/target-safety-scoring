"""Collect evidence for one target and turn it into organ-level liability scores.

Five evidence sources, each scored per organ on a 0-1 scale:

  curated     Open Targets safety liabilities (Bowes 2012, Lynch 2017, ToxCast, AOP-Wiki, ...)
  mouse       Open Targets mouse knockout phenotypes (MGI / IMPC), grouped by MP top-level class
  expression  GTEx v8 median TPM in the organ's tissues (exposure, not toxicity on its own)
  faers       openFDA FAERS disproportionality for drugs acting on the target
  literature  Europe PMC hit counts for target x organ-toxicity queries

The organ score is a weighted mean over the sources that have data for the target; sources with
no data are dropped and the remaining weights renormalised, and the coverage is reported.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import pandas as pd

from . import europepmc, faers, gtex, opentargets
from .organs import (LITERATURE_TERMS, MP_CLASS_TO_ORGAN, ORGANS, gtex_tissue_to_organ,
                     organs_for_text)

SOURCES = ["curated", "mouse", "expression", "faers", "literature"]
DEFAULT_WEIGHTS = {"curated": 0.30, "faers": 0.25, "mouse": 0.20, "literature": 0.15, "expression": 0.10}

# Drugs are used for FAERS only if they reached patients in meaningful numbers.
MARKETED_STAGES = {"APPROVAL", "PHASE_4", "WITHDRAWAL"}
MAX_DRUGS = 5


@dataclass
class TargetEvidence:
    symbol: str
    ensembl_id: str
    name: str = ""
    curated: list[dict] = field(default_factory=list)      # liability rows with mapped organs
    mouse: list[dict] = field(default_factory=list)        # phenotype rows with mapped organs
    expression: dict[str, float] = field(default_factory=dict)  # organ -> max median TPM
    drugs: list[dict] = field(default_factory=list)        # drugs used for FAERS
    faers: dict[str, dict] = field(default_factory=dict)   # organ -> {drug_frac, bg_frac, ror}
    faers_top_terms: list[tuple[str, int]] = field(default_factory=list)
    literature: dict[str, int] = field(default_factory=dict)  # organ -> hit count


def _symbol_query(symbol: str) -> str:
    return f'(TITLE:"{symbol}" OR ABSTRACT:"{symbol}")'


def collect(symbol: str, *, use_faers: bool = True, use_literature: bool = True) -> TargetEvidence:
    t = opentargets.resolve_target(symbol)
    raw = opentargets.target_evidence(t["id"])
    ev = TargetEvidence(symbol=raw["approvedSymbol"], ensembl_id=t["id"], name=raw.get("approvedName") or "")

    # curated safety liabilities: map event text plus tissue labels
    for s in raw.get("safetyLiabilities") or []:
        texts = [s.get("event") or ""] + [b.get("tissueLabel") or "" for b in s.get("biosamples") or []]
        organs = set().union(*(organs_for_text(x) for x in texts))
        ev.curated.append({"event": s.get("event"), "datasource": s.get("datasource"),
                           "tissues": [b.get("tissueLabel") for b in s.get("biosamples") or [] if b.get("tissueLabel")],
                           "organs": sorted(organs)})

    for m in raw.get("mousePhenotypes") or []:
        classes = [c["label"] for c in m.get("modelPhenotypeClasses") or []]
        organs = {MP_CLASS_TO_ORGAN[c] for c in classes if c in MP_CLASS_TO_ORGAN}
        ev.mouse.append({"phenotype": m.get("modelPhenotypeLabel"), "classes": classes, "organs": sorted(organs)})

    for tissue, tpm in gtex.median_tpm(t["id"]).items():
        o = gtex_tissue_to_organ(tissue)
        if o:
            ev.expression[o] = max(ev.expression.get(o, 0.0), tpm)

    if use_faers:
        _collect_faers(ev, raw)
    if use_literature:
        for organ, terms in LITERATURE_TERMS.items():
            n, _ = europepmc.search(f"{_symbol_query(ev.symbol)} AND {terms}", page_size=1)
            ev.literature[organ] = n
    return ev


def _organ_fracs(counts: dict[str, int]) -> dict[str, float]:
    total = sum(counts.values()) or 1
    out = dict.fromkeys(ORGANS, 0.0)
    for term, c in counts.items():
        for o in organs_for_text(term):
            out[o] += c / total
    return out


def _collect_faers(ev: TargetEvidence, raw: dict) -> None:
    rows = (raw.get("drugAndClinicalCandidates") or {}).get("rows") or []
    seen, candidates = set(), []
    for r in rows:
        if r.get("maxClinicalStage") not in MARKETED_STAGES:
            continue
        g = faers.generic_name(r["drug"]["name"])
        if g in seen:
            continue
        seen.add(g)
        n, counts = faers.reaction_counts(g)
        if n:
            candidates.append({"drug": g, "chembl": r["drug"]["id"], "stage": r["maxClinicalStage"],
                               "reports": n, "counts": counts})
    candidates.sort(key=lambda d: d["reports"], reverse=True)
    used = candidates[:MAX_DRUGS]
    ev.drugs = [{k: v for k, v in d.items() if k != "counts"} for d in used]
    if not used:
        return
    # pool the drugs with equal weight so one blockbuster does not dominate
    fracs = [_organ_fracs(d["counts"]) for d in used]
    drug_frac = {o: sum(f[o] for f in fracs) / len(fracs) for o in ORGANS}
    _, bg_counts = faers.background_counts()
    bg = _organ_fracs(bg_counts)
    for o in ORGANS:
        ror = (drug_frac[o] + 1e-3) / (bg[o] + 1e-3)
        ev.faers[o] = {"drug_frac": drug_frac[o], "bg_frac": bg[o], "ror": ror}
    pooled: dict[str, int] = {}
    for d in used:
        for term, c in d["counts"].items():
            pooled[term] = pooled.get(term, 0) + c
    ev.faers_top_terms = sorted(pooled.items(), key=lambda x: -x[1])[:15]


# ---------------------------------------------------------------- scoring

def source_scores(ev: TargetEvidence) -> pd.DataFrame:
    """organs x sources matrix of 0-1 scores; a column is NaN when the source has no data."""
    df = pd.DataFrame(index=ORGANS, columns=SOURCES, dtype=float)

    if ev.curated:
        for o in ORGANS:
            n = sum(o in c["organs"] for c in ev.curated)
            df.loc[o, "curated"] = 1 - 0.5 ** n          # 1 item -> 0.5, 2 -> 0.75, 3 -> 0.875
    if ev.mouse:
        for o in ORGANS:
            n = sum(o in m["organs"] for m in ev.mouse)
            df.loc[o, "mouse"] = 1 - 0.75 ** n
    if ev.expression:
        for o in ORGANS:
            tpm = ev.expression.get(o, 0.0)
            df.loc[o, "expression"] = min(1.0, math.log10(1 + tpm) / math.log10(101))  # 100 TPM -> 1
    if ev.faers:
        for o in ORGANS:
            ror = ev.faers[o]["ror"]
            df.loc[o, "faers"] = min(1.0, max(0.0, math.log2(ror)) / 2)  # 4-fold over background -> 1
    if ev.literature and sum(ev.literature.values()) > 0:
        top = max(ev.literature.values())
        for o in ORGANS:
            n = ev.literature.get(o, 0)
            # relative share within the target, damped when the absolute count is small
            df.loc[o, "literature"] = (n / top) * min(1.0, math.log10(1 + n) / 2)
    return df


def organ_scores(src: pd.DataFrame, weights: dict[str, float] | None = None) -> pd.Series:
    w = pd.Series(weights or DEFAULT_WEIGHTS).reindex(src.columns).fillna(0.0)
    have = src.notna()
    num = (src.fillna(0.0) * w).sum(axis=1)
    den = (have * w).sum(axis=1)
    return (num / den.where(den > 0)).fillna(0.0).sort_values(ascending=False)


def coverage(src: pd.DataFrame) -> list[str]:
    return [s for s in src.columns if src[s].notna().any()]
