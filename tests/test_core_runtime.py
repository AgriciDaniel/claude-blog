"""Core runtime location and re-execution (scripts/core_runtime.py)."""

from __future__ import annotations

import ast
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import core_runtime  # noqa: E402

# Developer tools run in the development environment (PyYAML, the test
# extras), so they keep the interpreter they are started with.
DEVELOPER_TOOLS = frozenset({"dependency_smoke", "validate_skills"})


def test_default_location_follows_xdg(monkeypatch, tmp_path):
    monkeypatch.delenv(core_runtime.RUNTIME_DIR_ENV, raising=False)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    assert core_runtime.venv_dir() == tmp_path / "claude-blog" / "core" / ".venv"


def test_runtime_dir_override(monkeypatch, tmp_path):
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, str(tmp_path))
    assert core_runtime.venv_dir() == tmp_path / "core" / ".venv"


@pytest.mark.parametrize("raw", ["relative/dir", "~/x", "/a/../b", "$HOME/x"])
def test_runtime_dir_override_must_be_resolved_absolute(monkeypatch, raw):
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, raw)
    with pytest.raises(ValueError):
        core_runtime.runtime_root()


def _fake_runtime(monkeypatch, tmp_path) -> Path:
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, str(tmp_path))
    python = core_runtime.venv_python()
    python.parent.mkdir(parents=True)
    python.write_text("#!/bin/sh\n")
    python.chmod(0o755)
    return python


@pytest.fixture
def system_interpreter(monkeypatch, tmp_path):
    """Look like a system interpreter: no venv prefix, no pyvenv.cfg, site enabled."""
    monkeypatch.delenv(core_runtime.REEXEC_ENV, raising=False)
    system_bin = tmp_path / "system" / "bin"
    system_bin.mkdir(parents=True)
    monkeypatch.setattr(sys, "prefix", sys.base_prefix)
    monkeypatch.setattr(sys, "executable", str(system_bin / "python3"))
    monkeypatch.setattr(sys, "flags", SimpleNamespace(no_site=0))
    calls: list = []
    monkeypatch.setattr(core_runtime.os, "execv", lambda path, argv: calls.append((path, argv)))
    return calls


def test_reexec_outside_a_venv(monkeypatch, tmp_path, system_interpreter):
    python = _fake_runtime(monkeypatch, tmp_path / "rt")
    monkeypatch.setattr(sys, "orig_argv", ["python3", "-E", "script.py", "--flag"])
    core_runtime.reexec_in_core_venv()
    assert system_interpreter == [(str(python), [str(python), "-E", "script.py", "--flag"])]


def test_no_reexec_inside_a_venv(monkeypatch, tmp_path, system_interpreter):
    _fake_runtime(monkeypatch, tmp_path / "rt")
    monkeypatch.setattr(sys, "prefix", "/some/venv")
    core_runtime.reexec_in_core_venv()
    assert system_interpreter == []


def test_no_reexec_from_a_venv_started_without_site(monkeypatch, tmp_path, system_interpreter):
    """Under -S a venv keeps sys.prefix == sys.base_prefix; pyvenv.cfg still marks it."""
    _fake_runtime(monkeypatch, tmp_path / "rt")
    other = tmp_path / "other-venv"
    (other / "bin").mkdir(parents=True)
    (other / "pyvenv.cfg").write_text("home = /usr/bin\n")
    monkeypatch.setattr(sys, "executable", str(other / "bin" / "python"))
    core_runtime.reexec_in_core_venv()
    assert system_interpreter == []


def test_no_reexec_under_no_site_flag(monkeypatch, tmp_path, system_interpreter):
    _fake_runtime(monkeypatch, tmp_path / "rt")
    monkeypatch.setattr(sys, "flags", SimpleNamespace(no_site=1))
    core_runtime.reexec_in_core_venv()
    assert system_interpreter == []


def test_no_reexec_into_itself(monkeypatch, tmp_path, system_interpreter):
    python = _fake_runtime(monkeypatch, tmp_path / "rt")
    monkeypatch.setattr(sys, "executable", str(python))
    monkeypatch.setattr(core_runtime, "_running_in_a_venv", lambda: False)
    core_runtime.reexec_in_core_venv()
    assert system_interpreter == []


def test_no_reexec_without_runtime(monkeypatch, tmp_path, system_interpreter):
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, str(tmp_path / "rt"))
    core_runtime.reexec_in_core_venv()
    assert system_interpreter == []


def test_reexec_can_be_turned_off(monkeypatch, tmp_path, system_interpreter):
    _fake_runtime(monkeypatch, tmp_path / "rt")
    monkeypatch.setenv(core_runtime.REEXEC_ENV, "0")
    core_runtime.reexec_in_core_venv()
    assert system_interpreter == []


def _imported_modules(tree: ast.Module) -> set[str]:
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names - {"__future__"}


def _needs_packages(name: str, trees: dict[str, ast.Module], seen: frozenset = frozenset()) -> bool:
    """True when the script imports a non-stdlib package, directly or through a sibling script."""
    for module in _imported_modules(trees[name]):
        if module in trees:
            if module not in seen and _needs_packages(module, trees, seen | {name}):
                return True
        elif module not in sys.stdlib_module_names:
            return True
    return False


def _is_main_guard(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.If)
        and isinstance(node.test, ast.Compare)
        and isinstance(node.test.left, ast.Name)
        and node.test.left.id == "__name__"
    )


def _starts_with_reexec_hook(tree: ast.Module) -> bool:
    """The first statement after the docstring and __future__ imports is the hook."""
    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            continue
        if isinstance(node, ast.ImportFrom) and node.module == "__future__":
            continue
        return _is_main_guard(node) and "_core_runtime.reexec_in_core_venv()" in ast.unparse(node)
    return False


def test_every_script_that_needs_packages_reexecs_before_importing():
    """A core script that needs third-party packages re-executes in the runtime first.

    Derived from each script's imports, so a new script or a new import is
    covered without editing this test.
    """
    trees = {
        path.stem: ast.parse(path.read_text(encoding="utf-8"))
        for path in sorted((ROOT / "scripts").glob("*.py"))
    }
    needs_hook = sorted(
        name for name, tree in trees.items()
        if name not in DEVELOPER_TOOLS | {"core_runtime"}
        and any(_is_main_guard(node) for node in tree.body)
        and _needs_packages(name, trees)
    )
    assert "blog_preflight" in needs_hook and "analyze_blog" in needs_hook, needs_hook
    missing = [name for name in needs_hook if not _starts_with_reexec_hook(trees[name])]
    assert not missing, f"scripts that import packages without the core runtime hook first: {missing}"
