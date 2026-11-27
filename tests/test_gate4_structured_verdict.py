"""Tests for Gate 4 structured review-verdict:v1 contract and fail-closed guards."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load_preflight():
    spec = importlib.util.spec_from_file_location(
        "blog_preflight_verdict_test", ROOT / "scripts" / "blog_preflight.py"
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_draft(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, preflight):
    monkeypatch.setenv("CLAUDE_BLOG_REVIEW_STATE_DIR", str(tmp_path / "state"))
    draft = tmp_path / "draft"
    draft.mkdir()
    (draft / "sample.md").write_text("---\ntitle: Sample\n---\n\n# Sample\n\nBody.\n", encoding="utf-8")
    (draft / "sample.html").write_text("<html><body>Body.</body></html>", encoding="utf-8")
    (draft / "sample.pdf").write_bytes(b"%PDF-1.4\n%%EOF\n")
    nonce = preflight._init_review_nonce(draft)
    return draft, nonce


def _verdict_block(payload: dict) -> str:
    return f"<!-- review-verdict:v1\n{json.dumps(payload, indent=2)}\n-->"


def _base_payload(nonce: str, **overrides) -> dict:
    payload = {
        "schema_version": 1,
        "nonce": nonce,
        "blocking": False,
        "reason": "cleared review gate; 93/100 overall, no P0",
        "overall_score": 93,
        "categories": {
            "Content Quality": 28,
            "SEO Optimization": 23,
            "E-E-A-T Signals": 14,
            "Technical Elements": 14,
            "AI Citation Readiness": 14,
        },
        "p0_open": [],
    }
    payload.update(overrides)
    return payload


def test_structured_verdict_allows_rewrite_before_after_prose_and_benign_p0_mentions(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    body = "\n".join([
        "## Blog Review Scorecard",
        "",
        "| Category | Before | After | Max |",
        "| Content Quality | 18 | 28 | 30 |",
        "| SEO Optimization | 16 | 23 | 25 |",
        "| E-E-A-T Signals | 10 | 14 | 15 |",
        "| Technical Elements | 11 | 14 | 15 |",
        "| AI Citation Readiness | 10 | 14 | 15 |",
        "",
        "### Overall Score: 93/100 (up from Overall Score: 65/100)",
        "",
        "Checked all P0 criteria across citations, facts, and structure.",
        "",
        "#### Critical (must fix before publishing)",
        "- None",
        "",
        f"Nonce: {nonce}",
        "BLOCKING: false (cleared review gate; 93/100 overall, no P0)",
        _verdict_block(_base_payload(nonce, baseline_overall_score=65)),
    ])
    (draft / "review.md").write_text(body, encoding="utf-8")

    result = preflight.gate_4_content_review(draft)
    assert result["passed"] is True, result
    assert result["score"] == 93
    assert not result["warnings"]


def test_structured_verdict_blocks_rewrite_score_regression(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    (draft / "review.md").write_text(
        _verdict_block(_base_payload(nonce, baseline_overall_score=95)),
        encoding="utf-8",
    )
    result = preflight.gate_4_content_review(draft)
    assert result["passed"] is False
    assert any("regressed below baseline" in v for v in result["violations"])


def test_structured_verdict_blocks_unresolved_critical_bullet_despite_blocking_false(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    body = "\n".join([
        "#### Critical (must fix before publishing)",
        "- Fabricated benchmark percentage in Section 3",
        "",
        _verdict_block(_base_payload(nonce)),
    ])
    (draft / "review.md").write_text(body, encoding="utf-8")
    result = preflight.gate_4_content_review(draft)
    assert result["passed"] is False
    assert any("Critical" in v for v in result["violations"])


def test_structured_verdict_blocks_open_p0_line_in_outer_prose(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    body = "\n".join([
        "- P0: broken canonical link in frontmatter",
        "",
        _verdict_block(_base_payload(nonce)),
    ])
    (draft / "review.md").write_text(body, encoding="utf-8")
    result = preflight.gate_4_content_review(draft)
    assert result["passed"] is False
    assert any("open P0" in v for v in result["violations"])


def test_structured_verdict_blocks_duplicate_blocks_and_sum_mismatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    dup = _verdict_block(_base_payload(nonce)) + "\n" + _verdict_block(_base_payload(nonce))
    (draft / "review.md").write_text(dup, encoding="utf-8")
    res_dup = preflight.gate_4_content_review(draft)
    assert res_dup["passed"] is False
    assert any("duplicate" in v for v in res_dup["violations"])

    bad_sum = _verdict_block(_base_payload(nonce, overall_score=95))
    (draft / "review.md").write_text(bad_sum, encoding="utf-8")
    res_sum = preflight.gate_4_content_review(draft)
    assert res_sum["passed"] is False
    assert any("inconsistent with its category scores" in v for v in res_sum["violations"])


def test_legacy_prose_verdict_is_rejected_in_v240(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    legacy = "\n".join([
        "### Overall Score: 92/100 - Exceptional",
        "Content Quality: 28/30",
        "SEO Optimization: 23/25",
        "E-E-A-T Signals: 14/15",
        "Technical Elements: 13/15",
        "AI Citation Readiness: 14/15",
        "zero P0 issues found",
        f"Nonce: {nonce}",
        "BLOCKING: false (cleared review gate; 92/100 overall, no P0)",
    ])
    (draft / "review.md").write_text(legacy, encoding="utf-8")
    result = preflight.gate_4_content_review(draft)
    assert result["passed"] is False
    assert any("review-verdict:v1" in v for v in result["violations"])


def test_structured_verdict_fails_closed_on_malformed_marker_and_duplicate_keys(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    # Unclosed review-verdict marker must NOT fall back to legacy prose.
    unclosed = "\n".join([
        "### Overall Score: 92/100 - Exceptional",
        "Content Quality: 28/30",
        "SEO Optimization: 23/25",
        "E-E-A-T Signals: 14/15",
        "Technical Elements: 13/15",
        "AI Citation Readiness: 14/15",
        "zero P0 issues found",
        f"Nonce: {nonce}",
        "BLOCKING: false (cleared review gate; 92/100 overall, no P0)",
        '<!-- review-verdict:v1\n{"blocking": true',
    ])
    (draft / "review.md").write_text(unclosed, encoding="utf-8")
    res_unclosed = preflight.gate_4_content_review(draft)
    assert res_unclosed["passed"] is False
    assert any("malformed or unclosed" in v for v in res_unclosed["violations"])

    # Duplicate JSON key must fail closed.
    dup_key = (
        '<!-- review-verdict:v1\n'
        '{"schema_version": 1, "nonce": "' + nonce + '", "blocking": true, "blocking": false, '
        '"reason": "ok", "overall_score": 92, "categories": {"Content Quality": 28, '
        '"SEO Optimization": 23, "E-E-A-T Signals": 14, "Technical Elements": 13, '
        '"AI Citation Readiness": 14}, "p0_open": []}\n-->'
    )
    (draft / "review.md").write_text(dup_key, encoding="utf-8")
    res_dup_key = preflight.gate_4_content_review(draft)
    assert res_dup_key["passed"] is False
    assert any("duplicate JSON key" in v for v in res_dup_key["violations"])

    # Huge >4300-digit integer must fail closed without uncaught ValueError.
    huge_int = (
        '<!-- review-verdict:v1\n'
        '{"schema_version": 1, "nonce": "' + nonce + '", "blocking": false, '
        '"reason": "ok", "overall_score": ' + ("9" * 5000) + ', "categories": {"Content Quality": 28, '
        '"SEO Optimization": 23, "E-E-A-T Signals": 14, "Technical Elements": 13, '
        '"AI Citation Readiness": 14}, "p0_open": []}\n-->'
    )
    (draft / "review.md").write_text(huge_int, encoding="utf-8")
    res_huge = preflight.gate_4_content_review(draft)
    assert res_huge["passed"] is False
    assert any("invalid JSON" in v for v in res_huge["violations"])


@pytest.mark.parametrize(
    "outer_line",
    [
        "BLOCKING: true - missing hero",
        "Nonce: tampered",
        "#### Critical\nFabricated statistic in section 2.",
        "1. P0: broken canonical link",
        "- **P0**: fabricated citation",
        "- [P0] missing author",
    ],
)
def test_structured_verdict_catches_outer_prose_bypass_variants(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outer_line: str
) -> None:
    preflight = _load_preflight()
    draft, nonce = _make_draft(tmp_path, monkeypatch, preflight)

    (draft / "review.md").write_text(
        outer_line + "\n\n" + _verdict_block(_base_payload(nonce)),
        encoding="utf-8",
    )
    result = preflight.gate_4_content_review(draft)
    assert result["passed"] is False, (outer_line, result)
