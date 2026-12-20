"""Benchmark: does the top-scored organ match the target's best-known clinical liability?

Usage:  python benchmark/run_benchmark.py   (writes benchmark/results/*.tsv and a summary)

Reports, for the full model and for ablations:
  top-1 / top-2 accuracy over the benchmark targets
  each source on its own (does a single evidence type already get there?)
  leave-one-source-out (what each source adds)
  "no curated" - drops the Open Targets curated liabilities, because those come partly from the
                 same literature as the benchmark labels; this is the less circular estimate.
A random ranking would score 1/7 = 0.14 top-1 and 2/7 = 0.29 top-2.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

from tss import scoring
from tss.organs import ORGANS

HERE = Path(__file__).parent
OUT = HERE / "results"


def rank_of(scores: pd.Series, organ: str) -> int:
    # ties broken pessimistically: the expected organ ranks below every organ with an equal score
    s = scores[organ]
    return int((scores > s).sum() + (scores == s).sum())


def evaluate(srcs: dict[str, pd.DataFrame], labels: dict[str, str], weights: dict[str, float]) -> dict:
    ranks = {}
    for sym, src in srcs.items():
        sub = src[[c for c in src.columns if weights.get(c, 0) > 0]]
        if sub.notna().sum().sum() == 0:
            ranks[sym] = len(ORGANS)  # no evidence at all counts as a miss
            continue
        ranks[sym] = rank_of(scoring.organ_scores(sub, weights), labels[sym])
    r = pd.Series(ranks)
    return {"top1": (r <= 1).mean(), "top2": (r <= 2).mean(), "mean_rank": r.mean(), "ranks": r}


def main() -> int:
    OUT.mkdir(exist_ok=True)
    bench = pd.read_csv(HERE / "targets.csv")
    labels = dict(zip(bench.symbol, bench.expected_organ))
    srcs, rows = {}, []
    for sym in bench.symbol:
        print(f"collecting {sym} ...", file=sys.stderr)
        ev = scoring.collect(sym)
        src = scoring.source_scores(ev)
        srcs[sym] = src
        sc = scoring.organ_scores(src)
        rows.append({"symbol": sym, "expected": labels[sym], "top_organ": sc.index[0],
                     "top_score": round(sc.iloc[0], 3), "expected_score": round(sc[labels[sym]], 3),
                     "rank": rank_of(sc, labels[sym]), "sources": ",".join(scoring.coverage(src)),
                     "faers_drugs": ",".join(d["drug"] for d in ev.drugs)})
        src.round(3).to_csv(OUT / f"{sym}_source_scores.tsv", sep="\t")
    per_target = pd.DataFrame(rows)
    per_target.to_csv(OUT / "per_target.tsv", sep="\t", index=False)

    W = scoring.DEFAULT_WEIGHTS
    configs = {"full model": W,
               "no curated (less circular)": {**W, "curated": 0}}
    for s in scoring.SOURCES:
        configs[f"only {s}"] = {k: (1.0 if k == s else 0.0) for k in W}
    for s in scoring.SOURCES:
        if s != "curated":
            configs[f"full minus {s}"] = {**W, s: 0}
    summary = []
    for name, w in configs.items():
        r = evaluate(srcs, labels, w)
        summary.append({"config": name, "top1": round(r["top1"], 3), "top2": round(r["top2"], 3),
                        "mean_rank": round(r["mean_rank"], 2)})
    summary = pd.DataFrame(summary)
    summary.to_csv(OUT / "summary.tsv", sep="\t", index=False)
    print(per_target.to_string(index=False))
    print()
    print(summary.to_string(index=False))
    print(f"\nrandom baseline: top1 {1/len(ORGANS):.3f}, top2 {2/len(ORGANS):.3f}; n = {len(bench)} targets")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
