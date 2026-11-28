"""Regression tests for the two-pass engineering + PYA security audit fixes (v2.4.0)."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(rel_path: str, module_name: str):
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_analyze_blog_crlf_table_and_citation_parity(tmp_path: Path) -> None:
    analyze_mod = _load("scripts/analyze_blog.py", "audit_analyze_crlf")
    lf_body = (
        "---\n"
        "title: CRLF Table Check\n"
        "description: Verify CRLF markdown matches LF analysis.\n"
        "author: Jane Doe\n"
        "---\n"
        "# CRLF Table Check\n\n"
        "## Benchmark\n\n"
        "Adoption rose 42% in 2026 ([Pew Research](https://www.pewresearch.org/study), 2026).\n\n"
        "| Metric | Value |\n"
        "| --- | --- |\n"
        "| Adoption | 42% |\n"
    )
    lf_path = tmp_path / "lf.md"
    crlf_path = tmp_path / "crlf.md"
    lf_path.write_bytes(lf_body.encode("utf-8"))
    crlf_path.write_bytes(lf_body.replace("\n", "\r\n").encode("utf-8"))

    res_lf = analyze_mod.analyze_file(str(lf_path))
    res_crlf = analyze_mod.analyze_file(str(crlf_path))
    assert res_lf["structured_data"]["table_count"] == 1
    assert res_crlf["structured_data"]["table_count"] == 1
    assert res_crlf["citations"] == res_lf["citations"]
    assert res_crlf["score"]["total"] == res_lf["score"]["total"]


def test_blog_hygiene_toc_renders_heading_ids_for_gate_5(tmp_path: Path) -> None:
    hygiene = _load("scripts/blog_hygiene.py", "audit_hygiene")
    render = _load("scripts/blog_render.py", "audit_render_toc")
    preflight = _load("scripts/blog_preflight.py", "audit_preflight_toc")

    filler = " ".join(["evidence"] * 1100)
    md = (
        "---\n"
        'title: "It\'s \'Great\' Guide"\n'
        "description: A long article verifying TOC anchor IDs and inline tags.\n"
        'date: "2026-11-27T10:00:00+02:00"\n'
        'lastUpdated: "2026-11-27T09:00:00Z"\n'
        "author: Jane Doe\n"
        "canonical: https://example.com/blog/toc-guide/\n"
        'tags: ["seo", "analytics", "content"]\n'
        "---\n"
        "# Guide\n\n"
        "## First Section\n\n"
        f"{filler}\n\n"
        "## Second Section\n\n"
        f"{filler}\n"
    )
    updated_md, changed = hygiene.insert_toc(md, min_words=500)
    assert changed is True
    assert "(#first-section)" in updated_md and "(#second-section)" in updated_md

    fm, body = render._parse_frontmatter(updated_md)
    assert fm["title"] == "It's 'Great' Guide"
    assert fm["tags"] == ["seo", "analytics", "content"]
    assert render._resolve_modified(fm) == "2026-11-27T09:00:00Z"

    html = render._markdown_to_html(body)
    assert 'id="first-section"' in html
    assert 'id="second-section"' in html

    parser = preflight._MetaParser()
    parser.feed(html)
    assert "#first-section" in parser.links
    assert "first-section" in parser.ids
    assert "second-section" in parser.ids


def test_blog_render_preserves_chart_svg_opacity_and_accessibility() -> None:
    chart = _load("skills/blog-chart/scripts/generate_chart_svg.py", "audit_chart_svg")
    render = _load("scripts/blog_render.py", "audit_render_svg")

    spec = {
        "type": "area",
        "id": "growth-area",
        "title": "Growth Curve {test}",
        "data": [{"label": "Q1", "value": 10}, {"label": "Q2", "value": 25}, {"label": "Q3", "value": 40}],
        "source": {"title": "Benchmark", "date": "2026"},
    }
    html_fig = chart.render_figure(spec, "html")
    sanitized = render._sanitize_body_html(html_fig)
    assert "aria-labelledby=" in sanitized
    assert "opacity=" in sanitized
    assert "font-weight=" in sanitized

    mdx_fig = chart.render_figure(spec, "mdx")
    assert "{test}" not in mdx_fig
    assert "&#123;test&#125;" in mdx_fig


def test_preflight_hero_unsupported_format_gate2_smil_and_gate4_added_artifact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    preflight = _load("scripts/blog_preflight.py", "audit_preflight_sec")
    monkeypatch.setenv("CLAUDE_BLOG_REVIEW_STATE_DIR", str(tmp_path / "state"))

    # _hero_check must not crash with KeyError on GIF decoded by Pillow
    gif_bytes = (
        b"GIF89a\xb0\x04v\x02\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00\x00"
        b",\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
    )
    violations, _ev = preflight._hero_check(tmp_path / "hero.png", gif_bytes)
    assert violations and any("unsupported" in v.lower() or "not a valid image" in v.lower() for v in violations)

    # Gate 2 active-content filter catches SMIL values lists, data:, <base>, and <meta refresh>
    hostile_html = (
        '<html><body>'
        '<base href="https://evil.example/">'
        '<meta http-equiv="refresh" content="0;url=https://evil.example/">'
        '<svg><animate attributeName="href" values="https://ok.example;javascript:alert(1)"/></svg>'
        '<a href="data:text/html,<script>alert(1)</script>">x</a>'
        '</body></html>'
    )
    audit = preflight._audit_document(hostile_html)
    joined = "\n".join(audit.active).lower()
    assert "<base" in joined
    assert "refresh" in joined
    assert "javascript:" in joined
    assert "data:" in joined

    # Gate 4 blocks newly added deliverable files after --init-review-nonce
    draft = tmp_path / "draft"
    draft.mkdir()
    (draft / "post.md").write_text("# Post\n", encoding="utf-8")
    preflight._init_review_nonce(draft)
    (draft / "chart.svg").write_text("<svg></svg>", encoding="utf-8")
    stale_violations, _warnings, stale_files = preflight._review_staleness(draft)
    assert "chart.svg" in stale_files
    assert any("file added after review" in v for v in stale_violations)


def test_google_report_css_breakout_and_google_auth_hardening(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    report = _load("skills/blog-google/scripts/google_report.py", "audit_google_report")
    escaped = report._css_string('evil.com"</style><script>alert(1)</script>')
    assert "</style>" not in escaped
    assert "<script>" not in escaped

    auth = _load("skills/blog-google/scripts/google_auth.py", "audit_google_auth")
    assert "[redacted]" in auth.redact_secrets("developer-token: " + "TESTDEV" + "123456")
    assert "[redacted]" in auth.redact_secrets("token=" + "1//" + "a" * 20)
    with pytest.raises(ValueError, match="untrusted OAuth"):
        auth._validate_google_oauth_uri("https://evil.example/token", auth.ALLOWED_OAUTH_TOKEN_URIS, "token_uri")

    bad_cfg = tmp_path / "google-api.json"
    bad_cfg.write_text("{corrupt json", encoding="utf-8")
    monkeypatch.setattr(auth, "CONFIG_PATH", str(bad_cfg))
    with pytest.raises(RuntimeError, match="Refusing to overwrite"):
        auth._save_config_value("api_key", "test")


def test_load_untrusted_root_active_persona_and_truncation(tmp_path: Path) -> None:
    loader = _load("scripts/load_untrusted_root.py", "audit_loader")
    cb = tmp_path / ".claude-blog"
    (cb / "personas").mkdir(parents=True)
    (cb / "active-persona.json").write_text('{"name": "../escape"}', encoding="utf-8")
    with pytest.raises(ValueError, match="invalid persona name"):
        loader._load_active_persona(tmp_path)

    (cb / "active-persona.json").write_text('{"name": "tech-editor"}', encoding="utf-8")
    (cb / "personas" / "tech-editor.json").write_text('{"name": "tech-editor", "tone": "direct"}', encoding="utf-8")
    path, content, _mtime = loader._load_active_persona(tmp_path)
    assert path.name == "tech-editor.json"
    assert '"tech-editor"' in content

    huge = "A" * (loader.MAX_FENCED_CHARS + 5000)
    fenced = loader.fence_content(tmp_path / "BRAND.md", huge, nonce="0" * 32, mtime=0.0)
    assert fenced.endswith("=== END UNTRUSTED PROJECT-ROOT CONTEXT (BRAND.md) [nonce: " + "0" * 32 + "] ===")
    assert "truncated" in fenced
