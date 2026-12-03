#!/usr/bin/env python3
"""Isolated Python runtime for the core claude-blog scripts.

The skills run core helpers as ``python3 "$BLOG_SCRIPT_DIR/<script>.py"``.
On systems whose Python refuses user-level package installs (PEP 668, as on
Debian 12+ and Ubuntu 23.04+), that interpreter can never import textstat,
Patchright or WeasyPrint. This module gives the core scripts their own venv
and re-executes them inside it, so every documented command keeps its form.

What setup installs
    By default only hash-locked inputs: ``requirements.lock`` with
    ``--require-hashes`` and NLTK's ``cmudict`` checked against a pinned
    SHA-256 digest. ``--with-presentation`` (the same opt-in ``install.sh``
    offers) also installs the ``presentation`` extra, which is resolved from
    PyPI without hash pinning, and Patchright's Chromium. Rendering, the
    Gate 3 visual check and hero images need that opt-in.

Runtime location
    ``$CLAUDE_BLOG_RUNTIME_DIR/core/.venv`` when ``CLAUDE_BLOG_RUNTIME_DIR``
    is set (the same root the blog-google, blog-audio and blog-notebooklm
    runtimes use), otherwise ``${XDG_DATA_HOME:-~/.local/share}/claude-blog/core/.venv``.

Re-execution
    :func:`reexec_in_core_venv` runs at the top of each core script's
    ``__main__`` block. It replaces the process with the venv interpreter,
    keeping every interpreter flag and argument, when the current
    interpreter is not already a venv and the runtime exists. On Windows,
    where ``os.execv`` returns to the caller before the new program ends, it
    runs the venv interpreter as a child instead and exits with its exit
    code. Without a runtime the script continues on the current interpreter.
    ``CLAUDE_BLOG_CORE_REEXEC=0`` turns re-execution off.

CLI (JSON on stdout)
    ``python3 scripts/core_runtime.py setup``   create or refresh the hash-locked runtime
    ``python3 scripts/core_runtime.py setup --with-presentation``
                                                also install the presentation extra
                                                (not hash-pinned) and Patchright Chromium
    ``python3 scripts/core_runtime.py check``   report each feature, change nothing
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Optional

REEXEC_ENV = "CLAUDE_BLOG_CORE_REEXEC"
RUNTIME_DIR_ENV = "CLAUDE_BLOG_RUNTIME_DIR"
REPO_ROOT = Path(__file__).resolve().parent.parent

# Upper bounds for the commands setup and check run, so a hung index, build
# or browser download fails with an error instead of blocking forever.
# INSTALL_TIMEOUT_SECONDS matches the other runtimes' setup_environment.py.
INSTALL_TIMEOUT_SECONDS = 900
PROBE_TIMEOUT_SECONDS = 60

PRESENTATION_FLAG = "--with-presentation"
PRESENTATION_NOTE = (
    "Note: presentation extras are resolved from PyPI without hash pinning "
    "(unlike the default hash-locked install)."
)
SETUP_COMMAND = "python3 scripts/core_runtime.py setup"

# Imports each feature needs, checked by ``check``. Core features come from
# the hash-locked requirements.lock; presentation features need the opt-in.
CORE_FEATURE_MODULES = {
    "analyze (textstat, BeautifulSoup)": ("textstat", "bs4"),
}
PRESENTATION_FEATURE_MODULES = {
    "render HTML and PDF (Markdown, WeasyPrint)": ("markdown", "weasyprint"),
    "visual gate and screenshots (Patchright)": ("patchright",),
    "hero images (Pillow, requests, google-genai)": ("PIL", "requests", "google.genai"),
}
CMUDICT_FEATURE = "readability corpus (NLTK cmudict)"
CHROMIUM_FEATURE = "Patchright Chromium binary"

# The CMU Pronouncing Dictionary that textstat loads through NLTK. NLTK's own
# downloader refuses a fake-IP DNS answer as an SSRF attempt, so setup fetches
# the file itself and checks it against the digest NLTK's index publishes.
CMUDICT = {
    "url": "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/corpora/cmudict.zip",
    "sha256": "d07cca47fd72ad32ea9d8ad1219f85301eeaf4568f8b6b73747506a71fb5afd6",
    "max_bytes": 4 * 1024 * 1024,
}


def runtime_root() -> Path:
    """The directory that holds the core runtime."""
    raw = os.environ.get(RUNTIME_DIR_ENV)
    if raw:
        path = Path(raw)
        if not path.is_absolute() or ".." in path.parts or "$" in raw or raw.startswith("~"):
            raise ValueError(f"{RUNTIME_DIR_ENV} must be a resolved absolute path")
        return path / "core"
    base = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(base) / "claude-blog" / "core"


def venv_dir() -> Path:
    return runtime_root() / ".venv"


def venv_python() -> Path:
    venv = venv_dir()
    return venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def _running_in_a_venv() -> bool:
    """True for any venv interpreter, including one started with ``-S``.

    ``site`` sets ``sys.prefix`` to the venv, so under ``-S`` the prefix test
    alone misses a venv; the ``pyvenv.cfg`` beside the interpreter does not.
    """
    if sys.prefix != sys.base_prefix:
        return True
    executable = Path(sys.executable)
    return (executable.parent.parent / "pyvenv.cfg").is_file() or (executable.parent / "pyvenv.cfg").is_file()


def reexec_in_core_venv() -> None:
    """Re-execute the running script in the core venv when one is installed.

    Skipped when turned off, when the interpreter is already a venv (this one
    or one the operator chose), and under ``-S``: a caller that asks for no
    site-packages gets none.
    """
    if os.environ.get(REEXEC_ENV, "1") == "0":
        return
    if sys.flags.no_site or _running_in_a_venv():
        return
    try:
        target = venv_python()
    except ValueError:
        return
    if not target.is_file() or not os.access(target, os.X_OK):
        return
    if os.path.abspath(sys.executable) == os.path.abspath(target):
        return
    argv = [str(target), *sys.orig_argv[1:]]
    sys.stdout.flush()
    sys.stderr.flush()
    if os.name == "nt":
        # Windows has no exec: os.execv starts the program and ends this
        # process at once, so the caller would lose the exit code and output.
        # The child is the script itself, so it gets no timeout, as with execv.
        result = subprocess.run(argv)
        raise SystemExit(result.returncode)
    os.execv(str(target), argv)


def _extra(name: str) -> list[str]:
    """Requirement strings of one optional-dependency group in pyproject.toml."""
    import tomllib

    data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return list(data["project"]["optional-dependencies"][name])


def _nltk_data_dir(python: Path) -> Path:
    """``<venv>/nltk_data``, one of the directories NLTK searches by default."""
    return python.parent.parent / "nltk_data"


def _cmudict_present(python: Path) -> bool:
    return (_nltk_data_dir(python) / "corpora" / "cmudict" / "cmudict").is_file()


def _install_cmudict(python: Path) -> None:
    request = urllib.request.Request(CMUDICT["url"], headers={"user-agent": "claude-blog-core-runtime"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(CMUDICT["max_bytes"] + 1)
    if len(data) > CMUDICT["max_bytes"]:
        raise RuntimeError("cmudict download is larger than expected")
    digest = hashlib.sha256(data).hexdigest()
    if digest != CMUDICT["sha256"]:
        raise RuntimeError(f"cmudict digest mismatch: {digest}")
    corpora = _nltk_data_dir(python) / "corpora"
    corpora.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=corpora) as staging:
        archive = Path(staging) / "cmudict.zip"
        archive.write_bytes(data)
        with zipfile.ZipFile(archive) as zf:
            for member in zf.namelist():
                if member.startswith("/") or ".." in Path(member).parts:
                    raise RuntimeError(f"unsafe path in cmudict archive: {member}")
            zf.extractall(staging)
        target = corpora / "cmudict"
        if target.exists():
            shutil.rmtree(target)
        shutil.move(str(Path(staging) / "cmudict"), str(target))
        shutil.copyfile(archive, corpora / "cmudict.zip")


def _subprocess(cmd: list[str], stage: str, timeout: int) -> subprocess.CompletedProcess:
    """Run ``cmd`` with captured text output; a timeout becomes a RuntimeError."""
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{stage} did not finish within {timeout} seconds and was stopped") from None


def _run(cmd: list[str], stage: str) -> None:
    result = _subprocess(cmd, stage, INSTALL_TIMEOUT_SECONDS)
    if result.returncode != 0:
        tail = (result.stderr or result.stdout).strip().splitlines()[-15:]
        raise RuntimeError(f"{stage} failed:\n" + "\n".join(tail))


def setup(with_presentation: bool = False) -> dict[str, Any]:
    """Create or refresh the runtime.

    Always: venv, hash-locked ``requirements.lock``, verified cmudict. With
    ``with_presentation``: also the presentation extra (not hash-pinned) and
    Patchright's Chromium.
    """
    venv = venv_dir()
    python = venv_python()
    venv.parent.mkdir(parents=True, exist_ok=True)
    if not python.is_file():
        _run([sys.executable, "-m", "venv", str(venv)], "venv creation")
    pip = [str(python), "-m", "pip", "install", "--disable-pip-version-check", "--quiet"]
    _run(pip + ["--require-hashes", "-r", str(REPO_ROOT / "requirements.lock")], "core dependencies (requirements.lock)")
    if not _cmudict_present(python):
        _install_cmudict(python)
    if with_presentation:
        print(PRESENTATION_NOTE, file=sys.stderr, flush=True)
        _run(pip + _extra("presentation"), "presentation dependencies (not hash-pinned)")
        _run([str(python), "-m", "patchright", "install", "chromium"], "Patchright Chromium download")
    report = check()
    report["presentation_requested"] = with_presentation
    return report


def _feature(available: bool, opt_in: bool) -> dict[str, Any]:
    return {
        "available": available,
        "installed_by": f"setup {PRESENTATION_FLAG} (not hash-pinned)" if opt_in else "setup",
    }


def _hints(report: dict[str, Any]) -> list[str]:
    hints = []
    if not report["ready"]:
        hints.append(f"Run: {SETUP_COMMAND}")
    if not report["presentation_ready"]:
        hints.append(
            "Rendering, the Gate 3 visual check and hero images need the opt-in presentation extra, "
            f"which is resolved from PyPI without hash pinning: {SETUP_COMMAND} {PRESENTATION_FLAG}"
        )
    return hints


def check() -> dict[str, Any]:
    """Report which features the runtime provides and which setup option adds each; changes nothing.

    ``ready`` covers the hash-locked core features, ``presentation_ready``
    the features that need ``setup --with-presentation``.
    """
    report: dict[str, Any] = {"runtime": str(venv_dir()), "ready": False, "presentation_ready": False, "features": {}}
    python = venv_python()
    found: dict[str, bool] = {}
    chromium = False
    if python.is_file():
        found = _probe_modules(python)
        if found.get("patchright"):
            chromium = _probe_chromium(python)
    core = {name: all(found.get(m) for m in mods) for name, mods in CORE_FEATURE_MODULES.items()}
    core[CMUDICT_FEATURE] = python.is_file() and _cmudict_present(python)
    presentation = {name: all(found.get(m) for m in mods) for name, mods in PRESENTATION_FEATURE_MODULES.items()}
    presentation[CHROMIUM_FEATURE] = chromium
    report["features"] = {
        **{name: _feature(ok, opt_in=False) for name, ok in core.items()},
        **{name: _feature(ok, opt_in=True) for name, ok in presentation.items()},
    }
    report["ready"] = all(core.values())
    report["presentation_ready"] = all(presentation.values())
    hints = _hints(report)
    if hints:
        report["hints"] = hints
    return report


def _probe_modules(python: Path) -> dict[str, bool]:
    probe = (
        "import importlib.util, json, sys\n"
        "def has(m):\n"
        "    try:\n"
        "        return importlib.util.find_spec(m) is not None\n"
        "    except ImportError:\n"
        "        return False\n"
        "print(json.dumps({m: has(m) for m in json.loads(sys.argv[1])}))\n"
    )
    all_modules = {
        m for group in (CORE_FEATURE_MODULES, PRESENTATION_FEATURE_MODULES) for mods in group.values() for m in mods
    }
    result = _subprocess(
        [str(python), "-c", probe, json.dumps(sorted(all_modules))], "module probe", PROBE_TIMEOUT_SECONDS
    )
    return json.loads(result.stdout) if result.returncode == 0 else {}


def _probe_chromium(python: Path) -> bool:
    result = _subprocess(
        [str(python), "-c", "from patchright.sync_api import sync_playwright\n"
         "with sync_playwright() as p:\n import os; print(os.path.exists(p.chromium.executable_path))"],
        "Patchright Chromium probe",
        PROBE_TIMEOUT_SECONDS,
    )
    return result.stdout.strip() == "True"


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Manage the isolated runtime for core claude-blog scripts.")
    sub = parser.add_subparsers(dest="command", required=True)
    setup_parser = sub.add_parser("setup", help="create or refresh the hash-locked runtime")
    setup_parser.add_argument(
        PRESENTATION_FLAG,
        dest="with_presentation",
        action="store_true",
        help="opt-in: also install the presentation extra (resolved from PyPI without hash pinning) "
        "and Patchright Chromium, for rendering, the Gate 3 visual check and hero images",
    )
    sub.add_parser("check", help="report which features are available; changes nothing")
    args = parser.parse_args(argv)
    try:
        report = setup(args.with_presentation) if args.command == "setup" else check()
    except (RuntimeError, OSError, ValueError) as exc:
        print(json.dumps({"ready": False, "error": str(exc)}, indent=2))
        return 1
    print(json.dumps(report, indent=2))
    if args.command == "setup" and args.with_presentation:
        return 0 if report["ready"] and report["presentation_ready"] else 1
    return 0 if report["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
