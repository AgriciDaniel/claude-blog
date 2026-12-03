"""Core runtime location and re-execution (scripts/core_runtime.py)."""

from __future__ import annotations

import ast
import json
import subprocess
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

    def fake_run(argv, **kwargs):
        calls.append(("subprocess.run", argv, kwargs))
        return subprocess.CompletedProcess(argv, 3)

    monkeypatch.setattr(core_runtime.subprocess, "run", fake_run)
    return calls


def _pin_runtime(monkeypatch, python: Path) -> None:
    """Fix the runtime path and venv test, so os.name can change for one call.

    pathlib picks its flavour from os.name, so nothing inside the call may
    build a Path from a string while os.name is switched.
    """
    monkeypatch.setattr(core_runtime, "venv_python", lambda: python)
    monkeypatch.setattr(core_runtime, "_running_in_a_venv", lambda: False)


def test_reexec_outside_a_venv(monkeypatch, tmp_path, system_interpreter):
    python = _fake_runtime(monkeypatch, tmp_path / "rt")
    monkeypatch.setattr(sys, "orig_argv", ["python3", "-E", "script.py", "--flag"])
    _pin_runtime(monkeypatch, python)
    with monkeypatch.context() as m:
        m.setattr(core_runtime.os, "name", "posix")
        core_runtime.reexec_in_core_venv()
    assert system_interpreter == [(str(python), [str(python), "-E", "script.py", "--flag"])]


def test_reexec_on_windows_runs_a_child_and_exits_with_its_code(monkeypatch, tmp_path, system_interpreter):
    """os.execv on Windows would end this process before the child finishes."""
    python = _fake_runtime(monkeypatch, tmp_path / "rt")
    monkeypatch.setattr(sys, "orig_argv", ["python3", "-E", "script.py", "--flag"])
    _pin_runtime(monkeypatch, python)
    with monkeypatch.context() as m:
        m.setattr(core_runtime.os, "name", "nt")
        with pytest.raises(SystemExit) as exited:
            core_runtime.reexec_in_core_venv()
    assert exited.value.code == 3
    assert system_interpreter == [("subprocess.run", [str(python), "-E", "script.py", "--flag"], {})]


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


# Setup: hash-locked by default, presentation extra only on request.


@pytest.fixture
def recorded_setup(monkeypatch, tmp_path):
    """setup() with every command recorded instead of run."""
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, str(tmp_path))
    python = core_runtime.venv_python()
    python.parent.mkdir(parents=True)
    python.write_text("")
    commands: list[tuple[str, list[str]]] = []
    monkeypatch.setattr(core_runtime, "_run", lambda cmd, stage: commands.append((stage, cmd)))
    monkeypatch.setattr(core_runtime, "_cmudict_present", lambda python: True)
    monkeypatch.setattr(core_runtime, "check", lambda: {"ready": True, "presentation_ready": False})
    return commands


def test_setup_installs_only_hash_locked_inputs_by_default(recorded_setup, capsys):
    report = core_runtime.setup()
    assert len(recorded_setup) == 1
    stage, cmd = recorded_setup[0]
    assert "--require-hashes" in cmd and cmd[-1].endswith("requirements.lock")
    assert report["presentation_requested"] is False
    assert "hash pinning" not in capsys.readouterr().err


def test_setup_with_presentation_installs_the_extra_and_says_it_is_not_hash_pinned(recorded_setup, capsys):
    report = core_runtime.setup(with_presentation=True)
    stages = [stage for stage, _ in recorded_setup]
    assert stages[0] == "core dependencies (requirements.lock)"
    assert "presentation dependencies (not hash-pinned)" in stages
    assert any(cmd[-3:] == ["patchright", "install", "chromium"] for _, cmd in recorded_setup)
    assert report["presentation_requested"] is True
    assert core_runtime.PRESENTATION_NOTE in capsys.readouterr().err


def test_cli_flag_name_matches_the_installers(monkeypatch):
    seen = []
    monkeypatch.setattr(core_runtime, "setup", lambda with_presentation=False: seen.append(with_presentation) or {
        "ready": True, "presentation_ready": with_presentation,
    })
    assert core_runtime.main(["setup"]) == 0
    assert core_runtime.main(["setup", "--with-presentation"]) == 0
    assert seen == [False, True]
    install_sh = (ROOT / "install.sh").read_text(encoding="utf-8")
    assert f"{core_runtime.PRESENTATION_FLAG})" in install_sh


def test_setup_with_presentation_fails_when_the_extra_is_still_missing(monkeypatch):
    monkeypatch.setattr(core_runtime, "setup", lambda with_presentation=False: {
        "ready": True, "presentation_ready": False,
    })
    assert core_runtime.main(["setup", "--with-presentation"]) == 1


# Check: every feature reported, opt-in features marked.


def _runtime_with_modules(monkeypatch, tmp_path, modules: dict[str, bool], cmudict: bool = True) -> list:
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, str(tmp_path))
    python = core_runtime.venv_python()
    python.parent.mkdir(parents=True)
    python.write_text("")
    monkeypatch.setattr(core_runtime, "_probe_modules", lambda python: modules)
    monkeypatch.setattr(core_runtime, "_cmudict_present", lambda python: cmudict)
    chromium_probes: list = []
    monkeypatch.setattr(core_runtime, "_probe_chromium", lambda python: chromium_probes.append(python) or True)
    return chromium_probes


def test_check_reports_presentation_features_as_needing_the_opt_in(monkeypatch, tmp_path):
    chromium_probes = _runtime_with_modules(monkeypatch, tmp_path, {"textstat": True, "bs4": True})
    report = core_runtime.check()
    assert report["ready"] is True
    assert report["presentation_ready"] is False
    features = report["features"]
    assert features["analyze (textstat, BeautifulSoup)"] == {"available": True, "installed_by": "setup"}
    assert features[core_runtime.CMUDICT_FEATURE]["available"] is True
    for name in [*core_runtime.PRESENTATION_FEATURE_MODULES, core_runtime.CHROMIUM_FEATURE]:
        assert features[name] == {"available": False, "installed_by": "setup --with-presentation (not hash-pinned)"}
    assert chromium_probes == []  # no Patchright, no browser probe
    [hint] = report["hints"]
    assert "--with-presentation" in hint and "without hash pinning" in hint


def test_check_with_everything_installed(monkeypatch, tmp_path):
    modules = {m: True for group in (core_runtime.CORE_FEATURE_MODULES, core_runtime.PRESENTATION_FEATURE_MODULES)
               for mods in group.values() for m in mods}
    _runtime_with_modules(monkeypatch, tmp_path, modules)
    report = core_runtime.check()
    assert report["ready"] is True and report["presentation_ready"] is True
    assert all(feature["available"] for feature in report["features"].values())
    assert "hints" not in report


def test_check_without_a_runtime(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, str(tmp_path))
    assert core_runtime.main(["check"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["ready"] is False and report["presentation_ready"] is False
    assert not any(feature["available"] for feature in report["features"].values())
    assert report["hints"][0] == f"Run: {core_runtime.SETUP_COMMAND}"


# Timeouts: no command setup or check runs can block forever.


def _hang(cmd, **kwargs):
    raise subprocess.TimeoutExpired(cmd, kwargs["timeout"])


def test_install_command_timeout_is_a_clear_error(monkeypatch):
    seen = []
    monkeypatch.setattr(core_runtime.subprocess, "run", lambda cmd, **kw: seen.append(kw["timeout"]) or _hang(cmd, **kw))
    with pytest.raises(RuntimeError, match=r"Patchright Chromium download did not finish within 900 seconds"):
        core_runtime._run(["python", "-m", "patchright", "install", "chromium"], "Patchright Chromium download")
    assert seen == [core_runtime.INSTALL_TIMEOUT_SECONDS]


def test_a_real_hung_command_is_stopped():
    with pytest.raises(RuntimeError, match=r"sleeper did not finish within 1 seconds"):
        core_runtime._subprocess([sys.executable, "-c", "import time; time.sleep(30)"], "sleeper", 1)


def test_check_probe_timeout_is_a_clear_error(monkeypatch, tmp_path, capsys):
    monkeypatch.setenv(core_runtime.RUNTIME_DIR_ENV, str(tmp_path))
    python = core_runtime.venv_python()
    python.parent.mkdir(parents=True)
    python.write_text("")
    seen = []
    monkeypatch.setattr(core_runtime.subprocess, "run", lambda cmd, **kw: seen.append(kw["timeout"]) or _hang(cmd, **kw))
    assert core_runtime.main(["check"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert report["error"] == "module probe did not finish within 60 seconds and was stopped"
    assert seen == [core_runtime.PROBE_TIMEOUT_SECONDS]


def test_every_subprocess_call_has_a_timeout():
    """Only the Windows re-exec is unbounded: that child is the script itself, as with os.execv."""
    tree = ast.parse((ROOT / "scripts" / "core_runtime.py").read_text(encoding="utf-8"))
    unbounded = []
    for func in ast.walk(tree):
        if not isinstance(func, ast.FunctionDef):
            continue
        for node in ast.walk(func):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "subprocess"
                and not any(kw.arg == "timeout" for kw in node.keywords)
            ):
                unbounded.append(func.name)
    assert unbounded == ["reexec_in_core_venv"]
