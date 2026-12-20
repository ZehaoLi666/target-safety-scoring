# Target safety report: PTGS1
prostaglandin-endoperoxide synthase 1 · ENSG00000095303 · generated 2026-12-11

> Research prototype built from public data. Scores rank where to look first; they are not a safety assessment and do not replace expert review.

## Organ-level liability scores
Overall liability (max organ score): **0.62**, highest in **gastrointestinal**.
Sources with data: curated, mouse, expression, faers, literature. Weights: curated 0.3, faers 0.25, mouse 0.2, literature 0.15, expression 0.1.

| organ | score | curated | mouse | expression | faers | literature |
|---|---|---|---|---|---|---|
| gastrointestinal | 0.62 | 0.94 | 0.76 | 1.00 | 0.09 | 0.43 |
| renal | 0.52 | 0.94 | 0.76 | 0.50 | 0.10 | 0.06 |
| respiratory | 0.40 | 0.94 | 0.25 | 0.63 | 0.01 | 0.04 |
| cardiovascular | 0.36 | 0.00 | 0.87 | 0.52 | 0.00 | 0.91 |
| haematologic | 0.24 | 0.00 | 0.82 | 0.58 | 0.00 | 0.14 |
| nervous | 0.20 | 0.00 | 0.68 | 0.39 | 0.00 | 0.19 |
| hepatic | 0.08 | 0.00 | 0.00 | 0.14 | 0.12 | 0.23 |

## Evidence
### Curated safety liabilities (Open Targets)
- Acute coronary syndrome _(ClinPGx; → unmapped)_
- Decrease, Population growth rate _(AOP-Wiki; → unmapped)_
- Decrease, Population growth rate _(AOP-Wiki; → unmapped)_
- Decrease, Population growth rate _(AOP-Wiki; → unmapped)_
- Decrease, Population growth rate _(AOP-Wiki; → unmapped)_
- Decrease, Population growth rate _(AOP-Wiki; → unmapped)_
- Decrease, Population growth rate _(AOP-Wiki; → unmapped)_
- Increased Mortality _(AOP-Wiki; → unmapped)_
- N/A, Reproductive failure _(AOP-Wiki; → unmapped)_
- Reduced, Reproductive Success _(AOP-Wiki; → unmapped)_
- Reduced, Reproductive Success _(AOP-Wiki; → unmapped)_
- Reduced, Reproductive Success _(AOP-Wiki; → unmapped)_
- Reduced, Reproductive Success _(AOP-Wiki; → unmapped)_
- Reduced, Reproductive Success _(AOP-Wiki; → unmapped)_
- dyspepsia — renal, pulmonary, gastrointestinal _(Bowes et al. (2012); → gastrointestinal, renal, respiratory)_
- gastric bleeding — renal, pulmonary, gastrointestinal _(Bowes et al. (2012); → gastrointestinal, renal, respiratory)_
- pulmonary bleeding — renal, pulmonary, gastrointestinal _(Bowes et al. (2012); → gastrointestinal, renal, respiratory)_
- renal dysfunction — renal, pulmonary, gastrointestinal _(Bowes et al. (2012); → gastrointestinal, renal, respiratory)_

### Mouse knockout phenotypes (MGI/IMPC via Open Targets)
- **cardiovascular** (7): abnormal blood flow velocity; abnormal circadian regulation of heart rate; abnormal circadian regulation of systemic arterial blood pressure; abnormal response of heart to induced stress; decreased brain blood flow rate; increased mean systemic arterial blood pressure; increased renal vascular resistance
- **haematologic** (6): decreased inflammatory response; decreased platelet aggregation; decreased susceptibility to induced arthritis; enlarged spleen; increased susceptibility to endotoxin shock; increased susceptibility to induced colitis
- **renal** (5): abnormal kidney morphology; abnormal urine homeostasis; decreased urine prostaglandin level; increased renal glomerular filtration rate; increased renal vascular resistance
- **gastrointestinal** (5): abnormal cecum morphology; abnormal stomach pH; decreased digestive secretion; enlarged cecum; increased susceptibility to induced colitis
- **nervous** (4): abnormal drinking behavior; abnormal nociception after inflammation; allodynia; increased thermal nociceptive threshold
- **respiratory** (1): increased bronchoconstrictive response

### Tissue expression (GTEx v8, max median TPM per organ)
gastrointestinal 170.7, respiratory 17.0, haematologic 13.8, cardiovascular 10.1, renal 9.0, nervous 5.1, hepatic 0.9

### Post-marketing adverse events (openFDA FAERS)
Drugs used: ACETAMINOPHEN (689,143 reports), ASPIRIN (568,560 reports), IBUPROFEN (286,924 reports), DICLOFENAC (166,966 reports), NAPROXEN (166,423 reports)

| organ | share of drug reports | share of all FAERS | ratio |
|---|---|---|---|
| hepatic | 0.016 | 0.014 | 1.18 |
| renal | 0.031 | 0.027 | 1.15 |
| gastrointestinal | 0.084 | 0.074 | 1.14 |
| respiratory | 0.036 | 0.036 | 1.01 |
| cardiovascular | 0.052 | 0.052 | 1.00 |
| nervous | 0.072 | 0.080 | 0.90 |
| haematologic | 0.026 | 0.033 | 0.82 |

Most frequent terms: drug ineffective (163,588), fatigue (127,894), pain (119,566), nausea (113,131), headache (98,320), off label use (97,087), diarrhoea (92,686), dyspnoea (91,239), arthralgia (80,280), dizziness (77,690)

### Literature (Europe PMC hit counts, target × organ-toxicity terms)
cardiovascular 65, gastrointestinal 36, hepatic 22, nervous 19, haematologic 15, renal 8, respiratory 6

## Mechanistic hypotheses (LLM, from retrieved abstracts)
_Not generated (run with --llm and Anthropic credentials)._

## Method notes and limitations
- Curated liabilities partly come from the same literature that defines well-known liabilities, so they inflate agreement on famous targets; the benchmark reports results with and without them.
- FAERS is spontaneous reporting: counts reflect indication, co-medication and reporting bias, not incidence. Drugs are pooled with equal weight; off-target effects of multi-target drugs are attributed to every target they hit.
- MedDRA terms are grouped into organs with keyword rules (src/tss/organs.py), not the licensed MedDRA SOC hierarchy.
- Expression indicates where the target is present, not that modulating it is harmful.
- Literature counts favour well-studied genes; they are normalised within each target.
