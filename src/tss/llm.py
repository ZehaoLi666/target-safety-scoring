"""LLM layer: turn retrieved literature into cited, pathway-level safety hypotheses.

Retrieval is done here (Europe PMC); the model only sees the abstracts it is given and is asked to
cite them by PMID. Every PMID in the answer is then checked against the retrieved set, and any
citation the model was not given is flagged in the report rather than silently trusted.

Credentials: the Anthropic client reads ANTHROPIC_API_KEY or an `ant auth login` profile.
Without credentials the report is produced without this section.
"""
from __future__ import annotations

import re

import anthropic

from . import europepmc
from .organs import LITERATURE_TERMS

MODEL = "claude-opus-5-5"

SYSTEM = (
    "You are a translational safety scientist supporting non-clinical target safety assessment. "
    "You are given abstracts retrieved for one drug target and one organ system. Using only these "
    "abstracts, write 2-4 mechanistic hypotheses for how modulating the target could cause toxicity "
    "in that organ. For each hypothesis give: the proposed mechanism and pathway, the direction of "
    "modulation (inhibition or activation) that raises the risk, the supporting PMIDs in square "
    "brackets, and how strong the evidence is (clinical, animal, in vitro, or speculative). "
    "Cite only PMIDs that appear in the abstracts. If the abstracts do not support a mechanism, say so "
    "plainly instead of filling the gap from general knowledge. Write plain Markdown bullet points, "
    "no preamble."
)


def retrieve(symbol: str, organ: str, n: int = 6) -> list[dict]:
    q = f'(TITLE:"{symbol}" OR ABSTRACT:"{symbol}") AND {LITERATURE_TERMS[organ]} AND HAS_ABSTRACT:y'
    _, hits = europepmc.search(q, page_size=n, with_abstracts=True)
    return [h for h in hits if h.get("pmid") and h.get("abstract")]


def _prompt(symbol: str, organ: str, docs: list[dict]) -> str:
    parts = [f"Target: {symbol}\nOrgan system: {organ}\n\nAbstracts:"]
    for d in docs:
        abstract = re.sub(r"<[^>]+>", "", d["abstract"])
        parts.append(f"\nPMID {d['pmid']} ({d.get('year')}, {d.get('journal')}): {d['title']}\n{abstract}")
    return "\n".join(parts)


def check_citations(text: str, docs: list[dict]) -> tuple[list[str], list[str]]:
    """(cited PMIDs that were retrieved, cited PMIDs that were NOT retrieved)."""
    allowed = {str(d["pmid"]) for d in docs}
    cited = set(re.findall(r"\b(\d{7,9})\b", text))
    return sorted(cited & allowed), sorted(cited - allowed)


def hypotheses(symbol: str, organ: str, client: anthropic.Anthropic | None = None) -> dict:
    docs = retrieve(symbol, organ)
    if not docs:
        return {"organ": organ, "text": "_No abstracts retrieved for this organ._", "docs": [],
                "unverified": [], "verified": []}
    client = client or anthropic.Anthropic()
    response = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        output_config={"effort": "high"},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": _prompt(symbol, organ, docs)}],
    )
    if response.stop_reason == "refusal":
        text = "_The model declined this request; no hypotheses generated._"
    else:
        text = "\n".join(b.text for b in response.content if b.type == "text").strip()
        if response.stop_reason == "max_tokens":
            text += "\n\n_(output truncated at max_tokens)_"
    verified, unverified = check_citations(text, docs)
    return {"organ": organ, "text": text, "docs": docs, "verified": verified, "unverified": unverified}


def available() -> bool:
    """True if credentials are configured: an env var or an `ant auth login` profile on disk.

    The SDK only resolves credentials when a request is sent, so constructing a client is not a test.
    """
    import os
    from pathlib import Path

    if os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_AUTH_TOKEN"):
        return True
    cfg = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "anthropic"
    return cfg.is_dir() and any(cfg.iterdir())
