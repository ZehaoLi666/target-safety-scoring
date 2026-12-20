# Target safety liability scoring

For a drug target (a human gene), this tool collects public safety evidence, scores the liability for each of seven organ systems, and writes a report that shows the evidence behind every score. It is meant for **early target triage**: deciding which organ systems need a closer look in non-clinical safety planning. It is a research prototype, not a safety assessment.

```
tss KCNH2
KCNH2: cardiovascular 0.78, nervous 0.13, gastrointestinal 0.09  -> reports/KCNH2.md
```

## Why

Target-related toxicity is a major cause of clinical attrition. The evidence for any one target is spread across human genetics, tissue expression, knockout animals, post-marketing reports and the literature. It is usually gathered by hand, which is slow and hard to reproduce. This tool puts that evidence in one place, scores it with rules that can be read and changed, and keeps each score traceable to its sources.

## Evidence sources

| source | what is used | organ mapping |
|---|---|---|
| **curated** | Open Targets safety liabilities (Bowes 2012, Lynch 2017, ToxCast, AOP-Wiki, ClinPGx, …) | event text and tissue label keywords |
| **mouse** | Mouse knockout phenotypes (MGI/IMPC) via Open Targets | Mammalian Phenotype top-level class |
| **expression** | GTEx v8 median TPM | GTEx tissue → organ |
| **faers** | openFDA FAERS reaction counts for up to 5 marketed drugs acting on the target (from Open Targets / ChEMBL) | MedDRA preferred term keywords |
| **literature** | Europe PMC hit counts for target × organ-toxicity queries | query per organ |

Organs: cardiovascular, hepatic, renal, nervous, haematologic, respiratory, gastrointestinal. All mapping rules are in [`src/tss/organs.py`](src/tss/organs.py).

## Scoring

Each source gives every organ a score between 0 and 1:

- **curated:** `1 − 0.5^n`, where n is the number of liabilities mapped to the organ.
- **mouse:** `1 − 0.75^n`, where n is the number of phenotypes mapped to the organ.
- **expression:** `log10(1+TPM) / log10(101)`, capped at 1 (100 TPM gives 1).
- **faers:** the share of the drugs' reports that fall in the organ is divided by the same share across all of FAERS. The score is `log2(ratio) / 2`, clipped to 0–1 (a 4-fold excess gives 1). Drugs are pooled with equal weight.
- **literature:** the organ's hit count divided by the target's top organ count, multiplied by `min(1, log10(1+hits)/2)` so that small counts are damped.

The organ score is a weighted mean of the source scores. Default weights: curated 0.30, faers 0.25, mouse 0.20, literature 0.15, expression 0.10. A source with no data for a target is left out, and the remaining weights are renormalised. The report lists which sources had data.

## LLM layer

Use `--llm` to add mechanistic hypotheses for the top organs:

1. The tool retrieves up to 6 Europe PMC abstracts for each target–organ pair.
2. Claude (`claude-opus-5-5`) is told to use only those abstracts and to cite them by PMID.
3. Every PMID in the answer is checked against the retrieved set. Any PMID that was not retrieved is flagged in the report.

This step needs Anthropic credentials: `ant auth login`, or set `ANTHROPIC_API_KEY`. Without them, the report is still written but has no hypotheses section.

## Benchmark

[`benchmark/targets.csv`](benchmark/targets.csv) lists 14 targets, each with a well-established clinical liability and the organ it affects:

- cardiovascular: KCNH2, ERBB2, KDR, SCN5A
- haematologic: JAK2, FLT3
- hepatic: ABCB11
- renal: SLC12A1, SLC12A3
- nervous: DRD2, GABRA1, CNR1
- respiratory: OPRM1
- gastrointestinal: PTGS1

The question is whether the top-scored organ is the expected one. A random ranking would get top-1 = 0.14 and top-2 = 0.29.

| configuration | top-1 | top-2 | mean rank |
|---|---|---|---|
| full model | **0.93** (13/14) | **1.00** | 1.07 |
| without curated liabilities (less circular) | **0.86** (12/14) | 0.93 | 1.21 |
| mouse only | 0.79 | 0.86 | 1.71 |
| literature only | 0.64 | 0.93 | 1.43 |
| curated only | 0.57 | 0.57 | 3.07 |
| FAERS only | 0.57 | 0.57 | 3.07 |
| expression only | 0.57 | 0.64 | 2.21 |

The only miss is OPRM1: respiratory depression ranks second, behind nervous-system effects. The combined score beats every single source. No single source is reliable alone: curated liabilities exist for only some targets, and FAERS is confounded by indication.

How to read these numbers:

- The set is small and was chosen by hand from textbook examples, so it overstates performance on novel targets.
- The curated liabilities and the literature both partly encode the same knowledge as the labels. The "without curated" row is the fairer estimate.
- The next step would be a larger set built independently of these sources, for example withdrawn-drug targets or labelled boxed warnings.

Reproduce: `python benchmark/run_benchmark.py`. Per-target results are written to `benchmark/results/`; example reports are in [`examples/`](examples/).

## Limitations

- FAERS is spontaneous reporting. Counts reflect indication, co-medication and reporting bias, not incidence. Multi-target drugs pass their effects to every target they hit; for example, dalfampridine appears under KCNH2.
- MedDRA's term → System Organ Class hierarchy is licensed, so terms are grouped with keyword rules. These rules are covered by tests, but they are approximate.
- Expression shows where the target is present, not that modulating it is harmful. It has the lowest weight.
- Direction of effect (inhibition vs. activation) is reported but not yet used in scoring.

## Use

```bash
python -m venv .venv && .venv/bin/pip install -e .
.venv/bin/tss KCNH2 ERBB2            # Markdown reports in reports/
.venv/bin/tss KCNH2 --llm            # add literature-grounded hypotheses
.venv/bin/shiny run app/app.py       # dashboard with adjustable weights
.venv/bin/pytest                     # tests
```

API responses are cached in `.cache/` so that reruns are fast and reproducible.
