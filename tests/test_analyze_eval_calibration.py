"""Golden calibration, Goodhart resistance, and multilingual tests for analyze_blog.py."""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import analyze_blog


def test_goodhart_spam_fixture_scores_below_70(tmp_path: Path) -> None:
    """Empty tags, 'consider' filler, prose 'schema.org', and masked unsourced stats must fail < 70."""
    spam = """---
title: Widgets Guide
description: Widgets guide explains widgets.
author: Jane Doe
slug: widgets
---
# Widgets Guide

<!-- ORIGINAL DATA -->
<!-- PERSONAL EXPERIENCE -->
<!-- UNIQUE INSIGHT -->

## Widgets Overview

We discuss schema.org and JSON-LD in prose without adding any real markup.
Consider this point. Imagine another point. About us and contact us.
First benchmark is 50% ([NIST](https://www.nist.gov/report), 2026).

## Unsourced Claims

Later we claim 50% growth with no citation anywhere near it.

Another paragraph claims 50% faster speed with zero evidence.

## Summary

Consider trying widgets today.
"""
    path = tmp_path / "spam.md"
    path.write_text(spam, encoding="utf-8")
    result = analyze_blog.analyze_file(str(path))

    assert result["score"]["total"] < 70, result["score"]
    # Empty originality tags earn 0 evidence_marker_count
    assert result["originality"]["evidence_marker_count"] == 0
    # Repeated 50% after one sourced 50% must not be masked
    assert result["citations"]["sourced_statistics"] == 1
    assert result["citations"]["unsourced_statistics"] == 2
    # Prose schema.org mention must earn 0 schema points
    assert result["score"]["category_details"]["technical_elements"]["breakdown"]["schema"] == 0
    # 'consider' and 'imagine' must not count as concrete examples
    assert result["engagement"]["example_count"] == 0


def test_high_craft_english_technical_post_without_html_comment_markers_scores_85_plus(tmp_path: Path) -> None:
    """A genuinely well-sourced, structured post without HTML comment hacks must score >= 85."""
    post = """---
title: Core Web Vitals Optimization for Technical Blogs
description: Practical Core Web Vitals optimization guide showing how technical blogs improve INP, LCP, and CLS using field data and clean rendering.
author: Maya Lin
date: 2026-10-10
lastUpdated: 2026-11-20
slug: cwv
image: /images/cwv-hero.webp
---
# Core Web Vitals Optimization for Technical Blogs

Core Web Vitals measure real user loading, interactivity, and visual stability on content pages.

> **Key Takeaways**
> - Optimizing hero media and server response times cut LCP by 34% in Chrome field datasets ([web.dev](https://developers.google.com/search/docs/appearance/core-web-vitals), 2026).
> - Reducing main-thread JavaScript improved INP below 200ms across tested technical sites ([W3C](https://www.w3.org/TR/event-timing/), 2026).
> - Reserving media dimensions prevents layout shift without blocking initial paint ([MDN](https://www.ietf.org/rfc/rfc9110.txt), 2026).

## How Core Web Vitals Measure Page Experience

**Largest Contentful Paint** is the render time of the largest visible image or text block in the viewport. For example, replacing an uncompressed banner with a preloaded WebP file reduced median LCP from 3.4s to 1.9s on our documentation site ([Google Search Central](https://developers.google.com/search/docs/appearance/core-web-vitals), 2026).

**Interaction to Next Paint** is the latency from user input to the next visual frame across the full page lifecycle. For instance, splitting long hydration tasks keeps event handlers under 50ms ([W3C Event Timing](https://www.w3.org/TR/event-timing/), 2026).

| Metric | Good Threshold | Primary Bottleneck |
| --- | --- | --- |
| LCP | <= 2.5s | Unoptimized hero asset |
| INP | <= 200ms | Long main-thread tasks |
| CLS | <= 0.1 | Unsized media slots |

## Methodology and Measured Improvements

Our team tested 42 static blog templates with a repeatable test setup and documented sample size across mobile profiles ([NIST](https://www.nist.gov/publications), 2026). We measured a 28% drop in total blocking time ([NIH Data](https://www.nih.gov/research), 2026) and linked our [performance checklist](/guides/performance-checklist), [image pipeline](/guides/image-pipeline), and [caching setup](/guides/caching-setup).

- Preload the primary hero image in `<head>`
- Reserve explicit width and height attributes on media
- Defer non-critical analytics scripts after hydration

![Hero image loading waterfall comparison](/images/cwv-waterfall.webp)
<img src="/images/inp-trace.webp" alt="Browser main thread trace after splitting hydration tasks" loading="lazy" srcset="/images/inp-trace.webp 1x" />

## Editorial Verification and Standards

**Cumulative Layout Shift** means the sum of unexpected layout shifts during a session. Read more on our [about us](/about) and [contact](/contact) pages, reviewed by our editorial fact-check desk. See also [SparkToro research](https://sparktoro.com/blog/core-web-vitals/) and [Pew Research](https://www.pewresearch.org/internet/).

<meta name="viewport" content="width=device-width, initial-scale=1">
<meta property="og:title" content="Core Web Vitals Optimization for Technical Blogs">
<meta property="og:description" content="Practical Core Web Vitals optimization guide.">
<meta property="og:image" content="https://example.com/images/cwv-hero.webp">
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@graph": [
    {"@type": "BlogPosting", "headline": "Core Web Vitals Optimization for Technical Blogs"},
    {"@type": "Person", "name": "Maya Lin"},
    {"@type": "Organization", "name": "Example Engineering"}
  ]
}
</script>
"""
    path = tmp_path / "cwv.md"
    path.write_text(post, encoding="utf-8")
    result = analyze_blog.analyze_file(str(path))

    assert result["score"]["total"] >= 85, result["score"]
    # Single-word hyphenless slug 'cwv' gets full 3/3 URL structure points
    assert result["score"]["category_details"]["seo_optimization"]["breakdown"]["url_structure"] == 3
    # No unsourced statistics
    assert result["citations"]["unsourced_statistics"] == 0


def test_french_kandel_moles_calibration_and_markdown_rendering(tmp_path: Path) -> None:
    """PR #108 (Crackx17): French profile uses Kandel-Moles calibrated band and renders cleanly in markdown."""
    post = """---
title: Optimisation technique du référencement éditorial
description: Guide pratique sur l'optimisation technique du référencement éditorial avec exemples concrets.
author: Claire Moreau
lang: fr-FR
slug: optimisation-seo
---
# Optimisation technique du référencement éditorial

Cet article présente une méthode claire pour structurer vos contenus techniques.

> **À retenir**
> - Les textes structurés améliorent la compréhension des lecteurs.

## Méthodologie et exemples concrets

**Le balisage sémantique** désigne l'organisation claire des titres et des paragraphes. Par exemple, notre équipe a mesuré 120 pages éditoriales selon une méthodologie reproductible ([W3C](https://www.w3.org/TR/html52/), 2026).

Consultez [À propos](/a-propos) et [Nous contacter](/nous-contacter).
"""
    path = tmp_path / "fr.md"
    path.write_text(post, encoding="utf-8")
    result = analyze_blog.analyze_file(str(path))

    assert result["language"] == "fr"
    assert result["readability"]["reading_model"] == "kandel_moles"
    assert "kandel_moles_reading_ease" in result["readability"]
    assert "flesch_reading_ease" not in result["readability"]
    assert result["ai_citation_readiness"]["has_tldr"] is True
    assert result["ai_citation_readiness"]["entity_definitions"] >= 1
    assert result["engagement"]["example_count"] >= 1
    assert result["score"]["category_details"]["eeat_signals"]["breakdown"]["trust"] == 3
    md = analyze_blog._format_markdown(result)
    assert "Kandel-Moles Reading Ease:" in md
    assert "N/A" not in md.split("### Readability", 1)[1].split("### Issues", 1)[0]


@pytest.mark.parametrize(
    "lang,title,body_snippet,expected_model",
    [
        (
            "es",
            "Guía técnica de rendimiento web",
            "Esta guía explica la optimización de rendimiento web. **El rendimiento web** es un indicador clave. Por ejemplo, probamos 50 sitios ([W3C](https://www.w3.org/), 2026). Ver [Sobre nosotros](/sobre-nosotros).",
            "fernandez_huerta",
        ),
        (
            "pt",
            "Guia prático de desempenho web",
            "Este guia explica a otimização de desempenho web. **Desempenho web** é um fator essencial. Por exemplo, testamos 40 páginas ([W3C](https://www.w3.org/), 2026). Veja [Sobre nós](/sobre-nos).",
            "flesch_pt",
        ),
        (
            "ru",
            "Оптимизация скорости загрузки сайта",
            "Эта статья объясняет оптимизацию скорости загрузки сайта. **Скорость загрузки** это ключевой показатель. Например, мы протестировали 60 страниц ([W3C](https://www.w3.org/), 2026). Раздел [О нас](/o-nas).",
            "oborneva",
        ),
        (
            "uk",
            "Оптимізація швидкості завантаження сайту",
            "Ця стаття пояснює оптимізацію швидкості завантаження сайту. **Швидкість завантаження** це ключовий показник. Наприклад, ми протестували 60 сторінок ([W3C](https://www.w3.org/), 2026). Розділ [Про нас](/pro-nas).",
            "flesch_uk",
        ),
    ],
)
def test_multilingual_profiles_unicode_topic_and_readability(
    tmp_path: Path, lang: str, title: str, body_snippet: str, expected_model: str
) -> None:
    """PR #89 (Hi-2025-Be): es, pt, ru, uk profiles score Unicode topic terms and readability cleanly."""
    post = f"""---
title: {title}
description: {title}
author: Alex Rivera
lang: {lang}
slug: post-{lang}
---
# {title}

{body_snippet}

## {title}

{body_snippet}
"""
    path = tmp_path / f"{lang}.md"
    path.write_text(post, encoding="utf-8")
    result = analyze_blog.analyze_file(str(path))

    assert result["language"] == lang
    assert result["readability"]["reading_model"] == expected_model
    assert result["ai_citation_readiness"]["purpose_statement"] is True
    assert result["ai_citation_readiness"]["entity_definitions"] >= 1
    assert result["engagement"]["example_count"] >= 1
    # Unicode title/body matching must give full 4/4 title score even for Cyrillic ru/uk
    assert result["score"]["category_details"]["seo_optimization"]["breakdown"]["title"] == 4
    md = analyze_blog._format_markdown(result)
    assert "Reading Ease:" in md
    assert "N/A" not in md.split("### Readability", 1)[1].split("### Issues", 1)[0]


def test_primary_source_domain_opt_in_and_validation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    post = """---
title: Clinical Benchmark Review
description: Review of clinical benchmark data.
author: Samira Patel
---
# Clinical Benchmark Review

## Findings

The cohort achieved 91% accuracy ([Example Lab](https://data.clinical-benchmark.example/report), 2026).
"""
    path = tmp_path / "bench.md"
    path.write_text(post, encoding="utf-8")

    default_res = analyze_blog.analyze_file(str(path))
    assert default_res["citations"]["tier_counts"][1] == 0

    custom_res = analyze_blog.analyze_file(str(path), primary_source_domains=["clinical-benchmark.example"])
    assert custom_res["citations"]["tier_counts"][1] == 1

    monkeypatch.setenv("CLAUDE_BLOG_PRIMARY_SOURCE_DOMAINS", "clinical-benchmark.example")
    env_res = analyze_blog.analyze_file(str(path))
    assert env_res["citations"]["tier_counts"][1] == 1

    for bad in ("com", "org", "*.example.com", "https://example.com", "bad/path", "127.0.0.1"):
        with pytest.raises(ValueError):
            analyze_blog._validate_primary_domain(bad)

    # CLI must exit nonzero on invalid --lang or --primary-source-domain
    import subprocess
    for extra_args in (["--lang", "zz"], ["--primary-source-domain", "com"], ["--primary-source-domain", "127.0.0.1"]):
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "analyze_blog.py"), str(path), *extra_args],
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 1, f"expected rc=1 for {extra_args}, got {proc.returncode}"
        assert "error" in json.loads(proc.stdout)


def test_language_profiles_json_schema_redos_safety_and_installer_parity() -> None:
    """Validate data/language-profiles.json schema, bounded regexes, and installer inventory parity."""
    profiles_path = ROOT / "data" / "language-profiles.json"
    data = json.loads(profiles_path.read_text(encoding="utf-8"))
    assert data["schema_version"] == 1
    profiles = data["profiles"]
    assert {"en", "id", "tr", "fr", "es", "pt", "ru", "uk"} <= set(profiles)

    pattern_fields = (
        "summary_labels", "about_patterns", "contact_patterns",
        "first_person_patterns", "methodology_patterns", "example_patterns",
    )
    for code, profile in profiles.items():
        read = profile["readability"]
        assert read["good_min"] < read["good_max"], code
        assert read["ok_min"] <= read["good_min"] and read["good_max"] <= read["ok_max"], code
        for field in pattern_fields:
            for pattern in profile[field]:
                re.compile(pattern)
                # Guard against catastrophic backtracking / unbounded bracket quantifiers
                assert ".*" not in pattern, f"unbounded .* in {code}.{field}: {pattern}"
                assert "[^]]+" not in pattern and r"[^\]]+" not in pattern, (
                    f"unbounded bracket quantifier in {code}.{field}: {pattern}"
                )

    # Verify Unix installer inventory ships skills/blog/data/language-profiles.json
    spec = importlib.util.spec_from_file_location("own_check", ROOT / "scripts" / "installer_ownership.py")
    assert spec and spec.loader
    own = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = own
    spec.loader.exec_module(own)
    dests = {str(p) for p in own.build_inventory(ROOT)[0]}
    assert "skills/blog/data/language-profiles.json" in dests
    win = (ROOT / "scripts" / "windows_installer_ownership.ps1").read_text(encoding="utf-8")
    assert "skills/blog/data/language-profiles.json" in win
