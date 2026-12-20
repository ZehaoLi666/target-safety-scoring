"""Per-target Markdown report."""
from __future__ import annotations

import datetime as dt
from collections import defaultdict

import pandas as pd

from . import scoring
from .scoring import TargetEvidence


def _table(df: pd.DataFrame) -> str:
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join([df.index.name or ""] + cols) + " |",
             "|" + "---|" * (len(cols) + 1)]
    for idx, row in df.iterrows():
        cells = ["–" if pd.isna(v) else (f"{v:.2f}" if isinstance(v, float) else str(v)) for v in row]
        lines.append("| " + " | ".join([str(idx)] + cells) + " |")
    return "\n".join(lines)


def build(ev: TargetEvidence, weights: dict | None = None, llm_results: list[dict] | None = None) -> str:
    src = scoring.source_scores(ev)
    org = scoring.organ_scores(src, weights)
    w = weights or scoring.DEFAULT_WEIGHTS
    out = [f"# Target safety report: {ev.symbol}",
           f"{ev.name} · {ev.ensembl_id} · generated {dt.date.today().isoformat()}",
           "",
           "> Research prototype built from public data. Scores rank where to look first; they are not a "
           "safety assessment and do not replace expert review.",
           "",
           "## Organ-level liability scores",
           f"Overall liability (max organ score): **{org.iloc[0]:.2f}**, highest in **{org.index[0]}**.",
           f"Sources with data: {', '.join(scoring.coverage(src))}. "
           f"Weights: {', '.join(f'{k} {v}' for k, v in w.items())}.",
           ""]
    tbl = src.copy()
    tbl.insert(0, "score", org.reindex(tbl.index))
    tbl = tbl.sort_values("score", ascending=False)
    tbl.index.name = "organ"
    out += [_table(tbl), ""]

    out += ["## Evidence", "### Curated safety liabilities (Open Targets)"]
    if ev.curated:
        for c in ev.curated:
            tissue = f" — {', '.join(c['tissues'])}" if c["tissues"] else ""
            organs = ", ".join(c["organs"]) or "unmapped"
            out.append(f"- {c['event']}{tissue} _({c['datasource']}; → {organs})_")
    else:
        out.append("- none recorded")

    out += ["", "### Mouse knockout phenotypes (MGI/IMPC via Open Targets)"]
    by_organ = defaultdict(list)
    for m in ev.mouse:
        for o in m["organs"]:
            by_organ[o].append(m["phenotype"])
    if by_organ:
        for o, ph in sorted(by_organ.items(), key=lambda x: -len(x[1])):
            shown = "; ".join(sorted(set(ph))[:8])
            out.append(f"- **{o}** ({len(ph)}): {shown}{' …' if len(set(ph)) > 8 else ''}")
    else:
        out.append("- no organ-mapped phenotypes")

    out += ["", "### Tissue expression (GTEx v8, max median TPM per organ)"]
    out.append(", ".join(f"{o} {t:.1f}" for o, t in sorted(ev.expression.items(), key=lambda x: -x[1])) or "not in GTEx")

    out += ["", "### Post-marketing adverse events (openFDA FAERS)"]
    if ev.drugs:
        out.append("Drugs used: " + ", ".join(f"{d['drug']} ({d['reports']:,} reports)" for d in ev.drugs))
        out.append("")
        out.append("| organ | share of drug reports | share of all FAERS | ratio |")
        out.append("|---|---|---|---|")
        for o, f in sorted(ev.faers.items(), key=lambda x: -x[1]["ror"]):
            out.append(f"| {o} | {f['drug_frac']:.3f} | {f['bg_frac']:.3f} | {f['ror']:.2f} |")
        out.append("")
        out.append("Most frequent terms: " + ", ".join(f"{t.lower()} ({c:,})" for t, c in ev.faers_top_terms[:10]))
    else:
        out.append("No marketed drugs with FAERS reports act on this target.")

    out += ["", "### Literature (Europe PMC hit counts, target × organ-toxicity terms)"]
    out.append(", ".join(f"{o} {n:,}" for o, n in sorted(ev.literature.items(), key=lambda x: -x[1])) or "not queried")

    out += ["", "## Mechanistic hypotheses (LLM, from retrieved abstracts)"]
    if llm_results:
        for r in llm_results:
            out += ["", f"### {r['organ']}", r["text"], ""]
            if r["docs"]:
                out.append("Sources given to the model: " + "; ".join(
                    f"PMID {d['pmid']} – {d['title']} ({d.get('year')})" for d in r["docs"]))
            if r["unverified"]:
                out.append(f"**Citation check: PMIDs not in the retrieved set — verify before use: "
                           f"{', '.join(r['unverified'])}**")
            elif r["docs"]:
                out.append("Citation check: every cited PMID was in the retrieved set.")
    else:
        out.append("_Not generated (run with --llm and Anthropic credentials)._")

    out += ["", "## Method notes and limitations",
            "- Curated liabilities partly come from the same literature that defines well-known liabilities, so "
            "they inflate agreement on famous targets; the benchmark reports results with and without them.",
            "- FAERS is spontaneous reporting: counts reflect indication, co-medication and reporting bias, not "
            "incidence. Drugs are pooled with equal weight; off-target effects of multi-target drugs are "
            "attributed to every target they hit.",
            "- MedDRA terms are grouped into organs with keyword rules (src/tss/organs.py), not the licensed "
            "MedDRA SOC hierarchy.",
            "- Expression indicates where the target is present, not that modulating it is harmful.",
            "- Literature counts favour well-studied genes; they are normalised within each target."]
    return "\n".join(out) + "\n"
