"""Command line: tss KCNH2 [--llm] [--out reports/]"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import report, scoring


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Score organ-level safety liabilities for a drug target.")
    ap.add_argument("symbols", nargs="+", help="HGNC gene symbols, e.g. KCNH2 ERBB2")
    ap.add_argument("--out", default="reports", help="folder for Markdown reports (default: reports/)")
    ap.add_argument("--llm", action="store_true", help="add Claude-generated mechanism hypotheses")
    ap.add_argument("--llm-organs", type=int, default=2, help="number of top organs to explain (default 2)")
    args = ap.parse_args(argv)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for sym in args.symbols:
        ev = scoring.collect(sym)
        org = scoring.organ_scores(scoring.source_scores(ev))
        llm_results = None
        if args.llm:
            from . import llm
            if not llm.available():
                print("no Anthropic credentials found (set ANTHROPIC_API_KEY or run `ant auth login`); "
                      "skipping hypotheses", file=sys.stderr)
            else:
                llm_results = [llm.hypotheses(ev.symbol, o) for o in org.index[: args.llm_organs]]
        path = out / f"{ev.symbol}.md"
        path.write_text(report.build(ev, llm_results=llm_results))
        top = ", ".join(f"{o} {s:.2f}" for o, s in org.head(3).items())
        print(f"{ev.symbol}: {top}  -> {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
