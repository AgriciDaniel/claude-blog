"""Pytest configuration for deterministic Brain unit/contract tests.

Pins the default evidence freshness clock (`CLAUDE_BLOG_BRAIN_AS_OF`) to the
last verified baseline date unless a caller explicitly overrides it, so unit
tests remain reproducible instead of failing solely because wall-clock time
advanced past `refresh_due`. Live freshness checks run separately in CI.
"""
from __future__ import annotations

import os

os.environ.setdefault("CLAUDE_BLOG_BRAIN_AS_OF", "2026-11-11")
