"""Marketplace layout that Claude Desktop accepts.

Claude Desktop refuses a plugin folder that holds a second plugin manifest
("plugin.json must be at .claude-plugin/plugin.json at the plugin root ...
found nested"). The claude-blog entry uses ``source: "./"``, so the whole
repository is its plugin folder, only the root manifest may exist, and the
marketplace ships only the single ``claude-blog`` plugin.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"


def test_no_nested_plugin_manifest_below_the_repository_root():
    root_manifest = (ROOT / ".claude-plugin" / "plugin.json").resolve()
    nested = [
        path.relative_to(ROOT).as_posix()
        for path in ROOT.rglob("plugin.json")
        if path.parent.name == ".claude-plugin"
        and path.resolve() != root_manifest
        and not {".git", ".venv", "node_modules"} & set(path.relative_to(ROOT).parts)
    ]
    assert not nested, f"nested plugin manifests break Claude Desktop installs: {nested}"


def test_marketplace_ships_only_single_claude_blog_plugin():
    marketplace = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
    entries = {entry["name"]: entry for entry in marketplace["plugins"]}
    assert marketplace["name"] == "agricidaniel-blog"
    assert list(entries) == ["claude-blog"]
    assert marketplace["plugins"][0]["name"] == "claude-blog"
    assert marketplace["plugins"][0]["source"] == "./"
    assert "blog-studio" not in entries
