"""Windows-safe file I/O, binary-flag AST guards, and offline fallback tests."""

from __future__ import annotations

import ast
import importlib.util
import os
import struct
import zlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _load(relative: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _make_png(width: int = 1200, height: int = 630) -> bytes:
    """Build a minimal valid PNG whose header contains byte 0x1A (Ctrl-Z)."""
    def _chunk(tag: bytes, payload: bytes) -> bytes:
        crc = zlib.crc32(tag + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + tag + payload + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = b"\x00" + b"\x00\x00\x00" * width
    idat = zlib.compress(raw)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + _chunk(b"IDAT", idat) + _chunk(b"IEND", b"")


def _function_contains_name(node: ast.AST, attr_name: str) -> bool:
    for child in ast.walk(node):
        if isinstance(child, ast.Constant) and child.value == attr_name:
            return True
        if isinstance(child, ast.Attribute) and child.attr == attr_name:
            return True
    return False


def test_every_non_directory_os_open_uses_o_binary() -> None:
    """Prevent Windows O_TEXT corruption (0x1A EOF truncation and CRLF translation)."""
    scan_roots = [ROOT / "scripts", *(ROOT / "skills").glob("*/scripts")]
    # Unix-only ownership engine intentionally opens POSIX directories via dir_fd.
    unix_only = {ROOT / "scripts" / "installer_ownership.py"}
    offenders: list[str] = []

    for directory in scan_roots:
        for path in sorted(directory.glob("*.py")):
            if path in unix_only:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            parents: dict[ast.AST, ast.AST] = {}
            for parent in ast.walk(tree):
                for child in ast.iter_child_nodes(parent):
                    parents[child] = parent

            for node in ast.walk(tree):
                if not (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "open"
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "os"
                ):
                    continue
                # Find enclosing function (or module) so flag variables built a line
                # above os.open(path, flags) are inspected accurately.
                scope: ast.AST = node
                while scope in parents and not isinstance(
                    scope, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Module)
                ):
                    scope = parents[scope]
                # Pure directory descriptor open (O_DIRECTORY) does not read bytes.
                # Inspect the call's own flags argument (or its local assignment),
                # never the entire enclosing function, so file os.open() calls in
                # the same function (e.g. write_text_atomic_no_follow) stay guarded.
                flags_arg = node.args[1] if len(node.args) >= 2 else None
                is_dir_open = _function_contains_name(node, "O_DIRECTORY")
                if not is_dir_open and isinstance(flags_arg, ast.Name):
                    if flags_arg.id in {"dir_flags", "directory_flags"}:
                        is_dir_open = True
                    else:
                        for stmt in ast.walk(scope):
                            if (
                                isinstance(stmt, ast.Assign)
                                and any(
                                    isinstance(t, ast.Name) and t.id == flags_arg.id
                                    for t in stmt.targets
                                )
                                and _function_contains_name(stmt.value, "O_DIRECTORY")
                            ):
                                is_dir_open = True
                                break
                if is_dir_open:
                    continue
                # Delegated wrapper like _open_no_follow(path, flags) receives flags from callers.
                if (
                    isinstance(scope, ast.FunctionDef)
                    and scope.name == "_open_no_follow"
                ):
                    continue
                if not _function_contains_name(scope, "O_BINARY"):
                    offenders.append(f"{path.relative_to(ROOT)}:{node.lineno}")

    assert not offenders, f"os.open() missing O_BINARY in: {offenders}"


def test_no_unlooped_capped_os_read() -> None:
    """Ensure capped raw os.read() calls loop until EOF instead of single-shot reads."""
    scan_roots = [ROOT / "scripts", *(ROOT / "skills").glob("*/scripts")]
    offenders: list[str] = []

    for directory in scan_roots:
        for path in sorted(directory.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            parents: dict[ast.AST, ast.AST] = {}
            for parent in ast.walk(tree):
                for child in ast.iter_child_nodes(parent):
                    parents[child] = parent

            for node in ast.walk(tree):
                if not (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "read"
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "os"
                ):
                    continue
                cur: ast.AST = node
                in_loop = False
                while cur in parents:
                    cur = parents[cur]
                    if isinstance(cur, (ast.While, ast.For)):
                        in_loop = True
                        break
                if not in_loop:
                    offenders.append(f"{path.relative_to(ROOT)}:{node.lineno}")

    assert not offenders, f"Single-shot os.read() outside loop: {offenders}"


def test_png_with_ctrl_z_byte_survives_hero_and_preflight_readers(tmp_path: Path) -> None:
    hero_mod = _load("scripts/generate_hero.py", "generate_hero_win_test")
    preflight_mod = _load("scripts/blog_preflight.py", "blog_preflight_win_test")

    png_bytes = _make_png(1200, 630)
    assert b"\x1a" in png_bytes
    hero_path = tmp_path / "hero.png"
    hero_path.write_bytes(png_bytes)

    assert hero_mod._hero_problem(hero_path) is None
    assert preflight_mod._read_bytes_no_follow(hero_path) == png_bytes


def test_generate_chart_svg_atomic_write_works_without_dir_fd(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    chart_mod = _load(
        "skills/blog-chart/scripts/generate_chart_svg.py", "chart_svg_win_test"
    )
    monkeypatch.setattr(os, "supports_dir_fd", set())
    target = tmp_path / "chart.svg"
    payload = "<svg xmlns='http://www.w3.org/2000/svg'>\n<rect width='10' height='10'/>\n</svg>\n"
    chart_mod.write_text_atomic_no_follow(target, payload)
    assert target.read_bytes() == payload.encode("utf-8")


def test_analyze_readability_falls_back_when_textstat_errors_offline(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    analyze_mod = _load("scripts/analyze_blog.py", "analyze_blog_offline_test")
    monkeypatch.setattr(analyze_mod, "HAS_TEXTSTAT", True)

    class _OfflineTextstat:
        @staticmethod
        def flesch_reading_ease(_text: str) -> float:
            raise LookupError("Resource cmudict not found (offline)")

    monkeypatch.setattr(analyze_mod, "textstat", _OfflineTextstat(), raising=False)
    sample = (
        "Clear engineering writing states the problem, shows the evidence, and "
        "explains the tradeoff in direct language. Short paragraphs keep complex "
        "ideas easy to scan and verify."
    )
    result = analyze_mod.analyze_readability(sample, language="en")
    assert result["reading_model"] == "flesch-estimate"
    assert result["estimated"] is True
    assert result["reading_ease"] > 0


def test_crlf_markdown_render_produces_lf_html_and_matching_body_hash(
    tmp_path: Path,
) -> None:
    render_mod = _load("scripts/blog_render.py", "blog_render_crlf_test")
    md_path = tmp_path / "crlf-post.md"
    md_text = (
        "---\r\n"
        "title: CRLF Render Test\r\n"
        "description: Verify CRLF drafts normalize cleanly.\r\n"
        "date: 2026-11-27\r\n"
        "author: Daniel Agrici\r\n"
        "---\r\n\r\n"
        "# CRLF Render Test\r\n\r\n"
        "First paragraph with CRLF line endings.\r\n\r\n"
        "Second paragraph with a code block:\r\n\r\n"
        "```python\r\nprint('hello')\r\n```\r\n"
    )
    md_path.write_bytes(md_text.encode("utf-8"))
    (tmp_path / "hero.png").write_bytes(_make_png(1200, 630))
    html_path = render_mod._render_html(md_path, tmp_path, "hero.png")
    raw_html = html_path.read_bytes()
    assert b"\r\n" not in raw_html
    start = raw_html.index(b"<!--bs-body:start-->") + len(b"<!--bs-body:start-->")
    end = raw_html.index(b"<!--bs-body:end-->")
    import hashlib, re

    match = re.search(rb'name="blog-body-sha256" content="([0-9a-f]{64})"', raw_html)
    assert match
    expected = hashlib.sha256(raw_html[start:end].replace(b"\r\n", b"\n")).hexdigest()
    assert match.group(1).decode("ascii") == expected
