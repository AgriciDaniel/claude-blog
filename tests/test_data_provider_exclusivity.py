"""Guards that keep removed third-party SEO data vendors out of setup docs and scoring.

DataForSEO is the only paid SEO data provider documented for claude-blog. The
Ahrefs and Semrush MCP setup sections were removed from docs/MCP-INTEGRATION.md,
and vendor domains no longer earn authoritative-source credit in
scripts/analyze_blog.py. These tests fail if either comes back, or if a source
tier list in an agent or the citation rules names one of these vendors again.

Neutral citations of published studies (brain ledger records, FLOW
bibliography, test fixtures that quote a study) are allowed and are not
scanned here.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_blog  # noqa: E402


# Brand names are matched case-insensitively when they are not ordinary words.
# "Profound", "Similar Web", "SE Ranking" and "Moz" are matched only in their
# capitalised brand form or as a domain, so prose such as "a profound shift",
# "similar web pages", "diagnose ranking" or "-moz-" CSS does not trip the guard.
VENDOR_RE = re.compile(
    r"(?i:\b("
    r"serpapi|bright ?data|brightdata|oxylabs|zenserp|serpstack|traject ?data|"
    r"ahrefs|semrush|seranking|keywords ?everywhere|kwrds|seo ?review ?tools|"
    r"similarweb|brightedge|tryprofound\.com|moz\.com"
    r")\b)"
    r"|\b(Profound|Similar Web|SE Ranking|Moz)\b"
)

VENDOR_DOMAINS = {
    "serpapi.com", "brightdata.com", "oxylabs.io", "zenserp.com",
    "serpstack.com", "trajectdata.com", "ahrefs.com", "similarweb.com",
    "semrush.com", "seranking.com", "tryprofound.com", "moz.com",
    "keywordseverywhere.com", "kwrds.ai", "seoreviewtools.com",
    "brightedge.com",
}

# Files whose source-tier lines decide which publishers the agents trust.
TIER_LIST_FILES = (
    "agents/blog-researcher.md",
    "agents/blog-reviewer.md",
    "skills/blog/references/content-rules.md",
    "skills/blog/references/ai-slop-detection.md",
)


def test_mcp_integration_doc_names_no_listed_vendor():
    text = (ROOT / "docs" / "MCP-INTEGRATION.md").read_text(encoding="utf-8")
    hits = [
        f"{number}: {line.strip()}"
        for number, line in enumerate(text.splitlines(), 1)
        if VENDOR_RE.search(line)
    ]
    assert hits == []


def test_authoritative_domain_lists_exclude_vendor_domains():
    listed = set(analyze_blog.TIER1_DOMAINS) | set(analyze_blog.TIER2_DOMAINS)
    hits = sorted(
        domain
        for domain in listed
        for vendor in VENDOR_DOMAINS
        if domain.lower() == vendor or domain.lower().endswith("." + vendor)
    )
    assert hits == []


def test_source_tier_lists_name_no_listed_vendor():
    # Paragraphs, not lines, so a tier sentence wrapped across lines (as in
    # ai-slop-detection.md) is still checked as one unit.
    hits = []
    for rel in TIER_LIST_FILES:
        text = (ROOT / rel).read_text(encoding="utf-8")
        for block in re.split(r"\n\s*\n|\n(?=\s*(?:[-*|]|\d+\.)\s)", text):
            flat = " ".join(block.split())
            if re.search(r"tier\s*2|\|\s*2 - ", flat, re.IGNORECASE) and VENDOR_RE.search(flat):
                hits.append(f"{rel}: {flat[:160]}")
    assert hits == []


def test_vendor_pattern_ignores_ordinary_words():
    for prose in (
        "AI Overviews caused a profound shift in clicks.",
        "The engine returns similar web pages for the query.",
        "Agencies promise rankings they cannot control.",
        "User-Agent: Mozilla/5.0 and -moz-appearance: none",
    ):
        assert VENDOR_RE.search(prose) is None, prose
    for brand in ("Ahrefs", "SEMrush", "Profound", "Similarweb", "SE Ranking", "moz.com"):
        assert VENDOR_RE.search(f"Tier 2: {brand} studies") is not None, brand
