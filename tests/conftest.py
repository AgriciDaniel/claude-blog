"""Shared fixtures for claude-blog tests."""

import os
import re
import sys
from pathlib import Path

import pytest

# Add scripts directory to path so we can import analyze_blog
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

# Browser-gated tests (rendered-DOM, WebSocket and service-worker checks) skip
# locally when no matching Chromium is installed, so a plain `pytest` never
# downloads a browser. CI installs the browser and sets this variable to "1";
# a browser skip then FAILS, so a missing or mismatched Chromium cannot make
# those tests silently vanish from the green count.
REQUIRE_BROWSER_ENV = "CLAUDE_BLOG_REQUIRE_BROWSER"
BROWSER_SKIP_REASON = re.compile(
    r"requires matching installed chromium|could not import 'patchright", re.IGNORECASE
)


# Tests that need a library from the `dev` extra (python-markdown, the Google
# API clients, Pillow, requests) skip when it is missing, so a bare `pytest` on
# a fresh checkout stays green. CI installs `.[dev]` and sets this variable to
# "1"; such a skip then FAILS, so a broken install cannot hide those tests.
REQUIRE_DEV_DEPS_ENV = "CLAUDE_BLOG_REQUIRE_DEV_DEPS"
DEV_DEPS_SKIP_REASON = re.compile(
    r"could not import '(?:markdown|googleapiclient|google\.analytics|PIL|requests)[.']"
)


def _skip_reason(report) -> str:
    longrepr = report.longrepr
    if isinstance(longrepr, tuple) and len(longrepr) == 3:
        return str(longrepr[2])
    return str(longrepr)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if not report.skipped or hasattr(report, "wasxfail"):
        return
    reason = _skip_reason(report)
    if os.environ.get(REQUIRE_BROWSER_ENV) == "1" and BROWSER_SKIP_REASON.search(reason):
        report.outcome = "failed"
        report.longrepr = (
            f"{REQUIRE_BROWSER_ENV}=1 forbids skipping browser-gated tests, but "
            f"{item.nodeid} skipped: {reason}\n"
            "Install the matching browser with `python -m patchright install chromium`."
        )
    elif os.environ.get(REQUIRE_DEV_DEPS_ENV) == "1" and DEV_DEPS_SKIP_REASON.search(reason):
        report.outcome = "failed"
        report.longrepr = (
            f"{REQUIRE_DEV_DEPS_ENV}=1 forbids skipping tests for a missing `dev` "
            f"extra library, but {item.nodeid} skipped: {reason}\n"
            'Install the test dependencies with `pip install -e ".[dev]"`.'
        )


@pytest.hookimpl(hookwrapper=True)
def pytest_make_collect_report(collector):
    # A module-level `pytest.importorskip` skips during collection, which the
    # runtest hook above never sees, so apply the dev-extra check here too.
    outcome = yield
    report = outcome.get_result()
    if os.environ.get(REQUIRE_DEV_DEPS_ENV) != "1" or not report.skipped:
        return
    reason = _skip_reason(report)
    if DEV_DEPS_SKIP_REASON.search(reason):
        report.outcome = "failed"
        report.longrepr = (
            f"{REQUIRE_DEV_DEPS_ENV}=1 forbids skipping tests for a missing `dev` "
            f"extra library, but {collector.nodeid} skipped at collection: {reason}\n"
            'Install the test dependencies with `pip install -e ".[dev]"`.'
        )


@pytest.fixture(autouse=True)
def _isolate_review_state_dir(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> None:
    """Keep test runs from polluting ~/.cache/claude-blog/review-nonces/."""
    if not os.environ.get("CLAUDE_BLOG_REVIEW_STATE_DIR"):
        state_dir = tmp_path_factory.mktemp("review-state")
        monkeypatch.setenv("CLAUDE_BLOG_REVIEW_STATE_DIR", str(state_dir))


@pytest.fixture
def sample_blog_post():
    """A minimal blog post with frontmatter and content."""
    return """---
title: How to Optimize Your Blog for AI Citations
description: Learn proven techniques for AI citation optimization.
author: Jane Doe
datePublished: 2026-01-15
dateModified: 2026-02-10
---

# How to Optimize Your Blog for AI Citations

According to a 2025 Ahrefs study, 43.8% of AI citations come from well-structured blog content. This guide covers the essential techniques.

## What Are AI Citations?

AI citations occur when platforms like ChatGPT, Perplexity, or Google AI Overviews reference your content. Research suggests that answer-first formatting and citing authoritative sources significantly increase AI citation visibility.

### Why They Matter

AI citations drive significant organic traffic. Sites with high citation rates see 2.5x more engagement.

## How Do You Optimize for AI Citations?

Follow these five steps to improve your AI citation readiness:

1. Use answer-first formatting in every section
2. Include sourced statistics from tier 1-3 sources
3. Structure content in 50-150 word chunks
4. Add FAQ schema markup
5. Keep content fresh with regular updates

## What Tools Should You Use?

Several tools help monitor search and AI visibility. Google Search Console reports search performance, and DataForSEO reports AI mentions.

![AI Citation Dashboard](https://images.unsplash.com/photo-example.jpg)

## FAQ

### How often should I update my blog posts?

Update blog posts at least every 30 days. According to research, 76% of top-cited content was updated within the last month.

### What is the ideal paragraph length?

Keep paragraphs between 50-150 words for optimal readability and AI extractability.
"""


@pytest.fixture
def sample_post_no_frontmatter():
    """A blog post without frontmatter."""
    return """# Simple Blog Post

This is a simple blog post without any frontmatter.

## Section One

Some content here with enough words to be counted as a real paragraph in the analyzer.
"""


@pytest.fixture
def sample_post_with_schema():
    """A blog post with JSON-LD schema."""
    return """---
title: Test Post
---

# Test Post

Some content.

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "BlogPosting",
  "headline": "Test Post",
  "author": {
    "@type": "Person",
    "name": "Jane Doe"
  }
}
</script>

<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [
    {
      "@type": "Question",
      "name": "What is this?",
      "acceptedAnswer": {
        "@type": "Answer",
        "text": "This is a test post."
      }
    }
  ]
}
</script>
"""
