"""Open Targets Platform (GraphQL): target lookup, curated safety liabilities,
mouse knockout phenotypes and drugs acting on the target."""
from __future__ import annotations

from .http import fetch_json

OT_URL = "https://api.platform.opentargets.org/api/v4/graphql"


def _gql(query: str, variables: dict) -> dict:
    data = fetch_json(OT_URL, json_body={"query": query, "variables": variables})
    if data.get("errors"):
        raise RuntimeError(data["errors"][0]["message"])
    return data["data"]


def resolve_target(symbol: str) -> dict:
    """Gene symbol -> {'id': Ensembl gene id, 'symbol': approved symbol}. Exact symbol match preferred."""
    q = """query($q:String!){ search(queryString:$q, entityNames:["target"], page:{index:0,size:10}){
             hits{ id name } } }"""
    hits = _gql(q, {"q": symbol})["search"]["hits"]
    if not hits:
        raise ValueError(f"target not found: {symbol}")
    exact = [h for h in hits if h["name"].upper() == symbol.upper()]
    h = (exact or hits)[0]
    return {"id": h["id"], "symbol": h["name"]}


TARGET_Q = """query($id:String!){ target(ensemblId:$id){
  id approvedSymbol approvedName
  safetyLiabilities{ event eventId datasource literature url
                     biosamples{ tissueLabel cellLabel } effects{ direction dosing } }
  mousePhenotypes{ modelPhenotypeId modelPhenotypeLabel modelPhenotypeClasses{ label } }
  drugAndClinicalCandidates{ count rows{ maxClinicalStage drug{ id name } } }
} }"""


def target_evidence(ensembl_id: str) -> dict:
    t = _gql(TARGET_Q, {"id": ensembl_id})["target"]
    if t is None:
        raise ValueError(f"no Open Targets record for {ensembl_id}")
    return t
