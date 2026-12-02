"""Compatibility boundaries for quality and independent delivery review."""
from pathlib import Path
import importlib.util
import json
import sys
import pytest

ROOT = Path(__file__).resolve().parents[1]

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

@pytest.mark.parametrize("score,threshold,passed", [(69,70,False),(70,70,True),(70,71,False),(90,90,True)])
def test_configurable_quality_gate_boundaries(monkeypatch, score, threshold, passed):
    gate = load("boundary_quality", "scripts/quality_gate.py")
    monkeypatch.setattr(gate, "_safe_analyze_file", lambda path: {"score":{"total":score,"issues":[]}})
    assert gate.DEFAULT_THRESHOLD == 70
    assert gate.analyze_post("post.md", threshold)["passed"] is passed

def _verdict(nonce: str, score: int, *, p0_open=None, reason: str = "review decision", outer: str = "") -> str:
    payload = {
        "schema_version": 1,
        "nonce": nonce,
        "blocking": False,
        "reason": reason,
        "overall_score": score,
        "categories": {
            "Content Quality": score - 63,
            "SEO Optimization": 22,
            "E-E-A-T Signals": 14,
            "Technical Elements": 14,
            "AI Citation Readiness": 13,
        },
        "p0_open": [] if p0_open is None else p0_open,
    }
    return f"Overall Score: {score}/100\n{outer}\nNonce: {nonce}\nBLOCKING: false ({reason})\n<!-- review-verdict:v1\n{json.dumps(payload)}\n-->\n"

@pytest.mark.parametrize("score,p0_open,outer,passed", [
    (89, [], "", False),
    (90, [], "", True),
    (90, ["unresolved fabricated statistic"], "", False),
    (90, [], "P0: unresolved fabricated statistic", False),
])
def test_delivery_score_and_explicit_p0_clearance(monkeypatch, tmp_path, score, p0_open, outer, passed):
    gate = load("boundary_preflight", "scripts/blog_preflight.py")
    monkeypatch.setenv("CLAUDE_BLOG_REVIEW_STATE_DIR", str(tmp_path / "state"))
    draft = tmp_path / "draft"; draft.mkdir()
    nonce = gate._init_review_nonce(draft)
    (draft / "review.md").write_text(_verdict(nonce, score, p0_open=p0_open, outer=outer))
    assert gate.gate_4_content_review(draft)["passed"] is passed


@pytest.mark.parametrize("mutation", [
    "duplicate-nonce", "conflicting-nonce",
    "missing-reason", "blank-reason", "duplicate-decision",
    "legacy-prose-without-verdict",
])
def test_delivery_rejects_ambiguous_review_fields(monkeypatch, tmp_path, mutation):
    gate = load("ambiguous_preflight", "scripts/blog_preflight.py")
    monkeypatch.setenv("CLAUDE_BLOG_REVIEW_STATE_DIR", str(tmp_path / "state"))
    draft = tmp_path / "draft"; draft.mkdir()
    nonce = gate._init_review_nonce(draft)
    review = _verdict(nonce, 90, reason="controlled review")
    if mutation == "legacy-prose-without-verdict":
        mutated = f"Overall Score: 90/100\nzero P0 issues\nNonce: {nonce}\nBLOCKING: false (controlled review)\n"
    elif mutation == "duplicate-nonce":
        mutated = review.replace(f"Nonce: {nonce}", f"Nonce: {nonce}\nNonce: {nonce}")
    elif mutation == "conflicting-nonce":
        mutated = review.replace(f"Nonce: {nonce}", f"Nonce: {nonce}\nNonce: {'0' * 32}")
    elif mutation == "missing-reason":
        mutated = review.replace("BLOCKING: false (controlled review)", "BLOCKING: false")
    elif mutation == "blank-reason":
        mutated = review.replace('"reason": "controlled review"', '"reason": "   "')
    else:
        mutated = review.replace("BLOCKING: false (controlled review)", "BLOCKING: false (first)\nBLOCKING: false (second)")
    (draft / "review.md").write_text(mutated)
    assert gate.gate_4_content_review(draft)["passed"] is False


def test_delivery_accepts_structured_verdict_with_resolved_p0(monkeypatch, tmp_path):
    gate = load("affirmative_preflight", "scripts/blog_preflight.py")
    monkeypatch.setenv("CLAUDE_BLOG_REVIEW_STATE_DIR", str(tmp_path / "state"))
    draft = tmp_path / "draft"; draft.mkdir()
    nonce = gate._init_review_nonce(draft)
    payload = {
        "schema_version": 1,
        "nonce": nonce,
        "blocking": False,
        "reason": "cleared all gates; 92/100 overall, no P0",
        "overall_score": 92,
        "categories": {
            "Content Quality": 29,
            "SEO Optimization": 22,
            "E-E-A-T Signals": 14,
            "Technical Elements": 14,
            "AI Citation Readiness": 13,
        },
        "p0_open": [],
        "p0_resolved": ["historical defect fixed"],
    }
    (draft / "review.md").write_text(
        f"Overall Score: 92/100\nResolved P0: historical defect fixed\nNonce: {nonce}\n"
        f"BLOCKING: false (cleared all gates; 92/100 overall, no P0)\n"
        f"<!-- review-verdict:v1\n{json.dumps(payload)}\n-->\n"
    )
    assert gate.gate_4_content_review(draft)["passed"] is True
