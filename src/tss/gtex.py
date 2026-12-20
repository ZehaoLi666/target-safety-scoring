"""GTEx Portal API v2: median gene expression (TPM) per tissue, GTEx v8."""
from __future__ import annotations

from .http import fetch_json

GTEX = "https://gtexportal.org/api/v2"


def median_tpm(ensembl_id: str) -> dict[str, float]:
    """Return {tissueSiteDetailId: median TPM}. Empty dict if the gene is not in GTEx."""
    ref = fetch_json(f"{GTEX}/reference/gene", params={"geneId": ensembl_id})
    genes = ref.get("data") or []
    if not genes:
        return {}
    gencode = genes[0]["gencodeId"]
    d = fetch_json(f"{GTEX}/expression/medianGeneExpression",
                   params={"gencodeId": gencode, "datasetId": "gtex_v8"})
    return {x["tissueSiteDetailId"]: float(x["median"]) for x in d.get("data", [])}
