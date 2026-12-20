"""Organ-system vocabulary and the rules that map each evidence type onto it.

MedDRA's term -> System Organ Class hierarchy is licensed, so FAERS preferred terms are
grouped with transparent keyword rules instead. Every rule lives in this file so it can be
reviewed and changed in one place; tests/test_organs.py pins the expected behaviour.
"""
from __future__ import annotations

import re

ORGANS = ["cardiovascular", "hepatic", "renal", "nervous", "haematologic", "respiratory", "gastrointestinal"]

# Keyword stems, matched at word starts (case-insensitive) in MedDRA preferred terms,
# safety-liability event names and tissue labels.
KEYWORDS: dict[str, list[str]] = {
    "cardiovascular": [
        "cardi", "heart", "myocard", "qt", "electrocardiogram", "torsade", "arrhythm", "tachycard",
        "bradycard", "fibrillation", "hypertens", "hypotens", "palpitat", "angina", "ventric", "atrial",
        "ejection fraction", "embolism", "thrombosis", "infarct", "vascular", "blood pressure", "syncope",
        "oedema peripheral", "aort", "arter",
    ],
    "hepatic": [
        "hepat", "liver", "transaminase", "alanine aminotransferase", "aspartate aminotransferase",
        "bilirubin", "jaundice", "cholesta", "gamma-glutamyl", "biliary", "bile",
    ],
    "renal": [
        "renal", "kidney", "nephr", "creatinine", "proteinuria", "glomerul", "oliguria", "anuria",
        "blood urea", "hypokalaemia", "hyponatraemia", "hyperkalaemia", "dehydration", "urin",
    ],
    "nervous": [
        "seizure", "convuls", "dizz", "somnolen", "sedation", "tremor", "neuropath", "paraesthes",
        "confusion", "depress", "anxiety", "suicid", "hallucinat", "extrapyramidal", "dyskines", "akathisia",
        "parkinson", "cognitive", "memory", "insomnia", "encephalopath", "neurolog", "nervous", "brain",
        "central nervous", "consciousness", "psychiatric", "psychot", "agitation", "dystonia", "headache",
    ],
    "haematologic": [
        "neutropen", "thrombocytopen", "anaemia", "anemia", "leukopen", "pancytopen", "agranulocyt",
        "myelosuppress", "bone marrow", "platelet", "haemoglobin", "white blood cell", "blood cell",
        "haemorrhag", "hemorrhag", "haematopoie", "hematopoie", "immune", "lymphopen", "whole blood", "spleen",
    ],
    "respiratory": [
        "respirat", "dyspnoea", "pneumonitis", "interstitial lung", "pulmonary", "lung", "apnoea",
        "hypoxia", "bronchospasm", "cough", "airway",
    ],
    "gastrointestinal": [
        "nausea", "vomit", "diarrh", "colitis", "abdominal", "gastr", "constipation", "pancreatit",
        "stomatitis", "dyspepsia", "ulcer", "intestin", "digestive", "alimentary", "oesophag", "bowel",
    ],
}

# Terms that look organ-specific but mostly describe the indication or a data artefact.
EXCLUDE = re.compile(r"drug ineffective|off label|product use|no adverse event|inappropriate schedule", re.I)

_PATTERNS = {
    organ: re.compile(r"\b(?:" + "|".join(re.escape(k) for k in kws) + r")", re.I)
    for organ, kws in KEYWORDS.items()
}

# Mammalian Phenotype top-level classes (as returned by Open Targets) -> organ.
MP_CLASS_TO_ORGAN = {
    "cardiovascular system phenotype": "cardiovascular",
    "liver/biliary system phenotype": "hepatic",
    "renal/urinary system phenotype": "renal",
    "nervous system phenotype": "nervous",
    "behavior/neurological phenotype": "nervous",
    "hematopoietic system phenotype": "haematologic",
    "immune system phenotype": "haematologic",
    "respiratory system phenotype": "respiratory",
    "digestive/alimentary phenotype": "gastrointestinal",
}

# GTEx v8 tissueSiteDetailId -> organ (tissues not listed are ignored).
def gtex_tissue_to_organ(tissue: str) -> str | None:
    t = tissue.lower()
    if t.startswith(("heart_", "artery_")):
        return "cardiovascular"
    if t == "liver":
        return "hepatic"
    if t.startswith("kidney_"):
        return "renal"
    if t.startswith("brain_") or t == "nerve_tibial":
        return "nervous"
    if t in ("whole_blood", "spleen", "cells_ebv-transformed_lymphocytes"):
        return "haematologic"
    if t == "lung":
        return "respiratory"
    if t.startswith(("colon_", "esophagus_", "stomach", "small_intestine")):
        return "gastrointestinal"
    return None


def organs_for_text(text: str) -> set[str]:
    """All organs whose keywords occur in `text` (a MedDRA term, event name or tissue label)."""
    if not text or EXCLUDE.search(text):
        return set()
    return {o for o, pat in _PATTERNS.items() if pat.search(text)}


# Europe PMC query fragments used for the literature evidence and for LLM retrieval.
LITERATURE_TERMS = {
    "cardiovascular": '(cardiotoxicity OR "QT prolongation" OR arrhythmia OR cardiomyopathy OR "heart failure" OR hypertension)',
    "hepatic": '(hepatotoxicity OR "liver injury" OR "drug-induced liver injury" OR cholestasis)',
    "renal": '(nephrotoxicity OR "kidney injury" OR "renal toxicity" OR "electrolyte disturbance")',
    "nervous": '(neurotoxicity OR seizure OR "extrapyramidal" OR sedation OR "psychiatric adverse")',
    "haematologic": '(myelosuppression OR neutropenia OR thrombocytopenia OR anemia OR "bone marrow toxicity")',
    "respiratory": '("respiratory depression" OR pneumonitis OR "pulmonary toxicity" OR bronchospasm)',
    "gastrointestinal": '("gastrointestinal toxicity" OR diarrhea OR colitis OR "gastric ulcer" OR "GI bleeding")',
}
