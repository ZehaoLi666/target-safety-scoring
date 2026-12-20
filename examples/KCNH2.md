# Target safety report: KCNH2
potassium voltage-gated channel subfamily H member 2 · ENSG00000055118 · generated 2026-12-11

> Research prototype built from public data. Scores rank where to look first; they are not a safety assessment and do not replace expert review.

## Organ-level liability scores
Overall liability (max organ score): **0.78**, highest in **cardiovascular**.
Sources with data: curated, mouse, expression, faers, literature. Weights: curated 0.3, faers 0.25, mouse 0.2, literature 0.15, expression 0.1.

| organ | score | curated | mouse | expression | faers | literature |
|---|---|---|---|---|---|---|
| cardiovascular | 0.78 | 0.75 | 0.97 | 0.79 | 0.55 | 1.00 |
| nervous | 0.13 | 0.00 | 0.00 | 0.93 | 0.05 | 0.18 |
| gastrointestinal | 0.09 | 0.00 | 0.00 | 0.94 | 0.00 | 0.01 |
| respiratory | 0.09 | 0.00 | 0.00 | 0.34 | 0.22 | 0.01 |
| renal | 0.06 | 0.00 | 0.00 | 0.14 | 0.17 | 0.01 |
| haematologic | 0.03 | 0.00 | 0.00 | 0.27 | 0.00 | 0.01 |
| hepatic | 0.00 | 0.00 | 0.00 | 0.03 | 0.00 | 0.01 |

## Evidence
### Curated safety liabilities (Open Targets)
- receptor binding _(ToxCast; → unmapped)_
- Increased Mortality _(AOP-Wiki; → unmapped)_
- Reduced, survival _(AOP-Wiki; → unmapped)_
- Torsades de Point _(ClinPGx; → cardiovascular)_
- prolongation of QT interval of ECG — cardiovascular system _(Bowes et al. (2012); → cardiovascular)_

### Mouse knockout phenotypes (MGI/IMPC via Open Targets)
- **cardiovascular** (12): abnormal aortic sac morphology; abnormal blood circulation; abnormal bulbus cordis morphology; abnormal cardiac outflow tract development; abnormal cardiovascular system physiology; abnormal heart development; abnormal heart looping; abnormal heart morphology …

### Tissue expression (GTEx v8, max median TPM per organ)
gastrointestinal 75.2, nervous 71.0, cardiovascular 36.9, respiratory 3.8, haematologic 2.5, renal 0.9, hepatic 0.1

### Post-marketing adverse events (openFDA FAERS)
Drugs used: DALFAMPRIDINE (71,578 reports), SOTALOL (16,759 reports), AMIODARONE (11,372 reports), DOFETILIDE (10,516 reports), AMIFAMPRIDINE (2,964 reports)

| organ | share of drug reports | share of all FAERS | ratio |
|---|---|---|---|
| cardiovascular | 0.112 | 0.052 | 2.14 |
| respiratory | 0.049 | 0.036 | 1.35 |
| renal | 0.034 | 0.027 | 1.26 |
| nervous | 0.086 | 0.080 | 1.07 |
| gastrointestinal | 0.064 | 0.074 | 0.87 |
| haematologic | 0.027 | 0.033 | 0.83 |
| hepatic | 0.009 | 0.014 | 0.66 |

Most frequent terms: gait disturbance (11,875), drug ineffective (11,476), fall (8,820), fatigue (8,175), dizziness (6,122), asthenia (5,823), balance disorder (5,286), multiple sclerosis relapse (4,806), nausea (4,727), headache (4,720)

### Literature (Europe PMC hit counts, target × organ-toxicity terms)
cardiovascular 630, nervous 116, haematologic 15, renal 14, respiratory 11, hepatic 9, gastrointestinal 7

## Mechanistic hypotheses (LLM, from retrieved abstracts)
_Not generated (run with --llm and Anthropic credentials)._

## Method notes and limitations
- Curated liabilities partly come from the same literature that defines well-known liabilities, so they inflate agreement on famous targets; the benchmark reports results with and without them.
- FAERS is spontaneous reporting: counts reflect indication, co-medication and reporting bias, not incidence. Drugs are pooled with equal weight; off-target effects of multi-target drugs are attributed to every target they hit.
- MedDRA terms are grouped into organs with keyword rules (src/tss/organs.py), not the licensed MedDRA SOC hierarchy.
- Expression indicates where the target is present, not that modulating it is harmful.
- Literature counts favour well-studied genes; they are normalised within each target.
