import pandas as pd

from tss import scoring
from tss.llm import check_citations
from tss.organs import gtex_tissue_to_organ, organs_for_text


def test_meddra_terms_map_to_expected_organs():
    assert organs_for_text("ELECTROCARDIOGRAM QT PROLONGED") == {"cardiovascular"}
    assert organs_for_text("DRUG-INDUCED LIVER INJURY") == {"hepatic"}
    assert organs_for_text("ACUTE KIDNEY INJURY") == {"renal"}
    assert organs_for_text("NEUTROPENIA") == {"haematologic"}
    assert organs_for_text("RESPIRATORY DEPRESSION") >= {"respiratory"}
    assert organs_for_text("GASTRIC ULCER HAEMORRHAGE") >= {"gastrointestinal"}


def test_blood_pressure_is_not_haematologic():
    assert organs_for_text("BLOOD PRESSURE INCREASED") == {"cardiovascular"}


def test_non_events_are_ignored():
    assert organs_for_text("DRUG INEFFECTIVE") == set()
    assert organs_for_text("OFF LABEL USE") == set()


def test_gtex_tissues():
    assert gtex_tissue_to_organ("Heart_Left_Ventricle") == "cardiovascular"
    assert gtex_tissue_to_organ("Kidney_Cortex") == "renal"
    assert gtex_tissue_to_organ("Testis") is None


def test_missing_sources_are_renormalised():
    src = pd.DataFrame({"curated": [1.0, 0.0], "faers": [float("nan")] * 2},
                       index=["cardiovascular", "hepatic"])
    org = scoring.organ_scores(src, {"curated": 0.5, "faers": 0.5})
    assert org["cardiovascular"] == 1.0  # faers has no data, so curated carries the full weight


def test_citation_check_flags_unretrieved_pmids():
    docs = [{"pmid": "19949402"}]
    ok, bad = check_citations("mechanism [19949402]; also [12345678]", docs)
    assert ok == ["19949402"] and bad == ["12345678"]
