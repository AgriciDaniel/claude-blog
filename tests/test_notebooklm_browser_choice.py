"""Browser choice for the blog-notebooklm skill (config.browser_choice).

Google publishes Chrome for Windows, macOS and Linux x86-64 only. On Linux
ARM the skill installs and drives Patchright's bundled Chromium. No browser
is launched here: the Patchright launcher is a fake.
"""

from __future__ import annotations

import importlib
import platform
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "blog-notebooklm" / "scripts"
MODULES = ("config", "runtime_paths", "browser_utils")


@pytest.fixture
def config(tmp_path, monkeypatch):
    """The skill's config module, which imports without Patchright."""
    monkeypatch.setenv("CLAUDE_BLOG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.delenv("CLAUDE_BLOG_NOTEBOOKLM_BROWSER", raising=False)
    monkeypatch.syspath_prepend(str(SCRIPTS))
    for name in MODULES:
        sys.modules.pop(name, None)
    yield importlib.import_module("config")
    for name in MODULES:
        sys.modules.pop(name, None)


@pytest.fixture
def browser_utils(config):
    """browser_utils imports Patchright at module level."""
    pytest.importorskip("patchright.sync_api")
    return importlib.import_module("browser_utils")


@pytest.mark.parametrize(
    ("system", "machine", "expected"),
    [
        ("linux", "aarch64", "chromium"),
        ("linux", "armv7l", "chromium"),
        ("linux", "x86_64", "chrome"),
        ("darwin", "arm64", "chrome"),
        ("win32", "AMD64", "chrome"),
    ],
)
def test_platform_default(config, monkeypatch, system, machine, expected):
    monkeypatch.setattr(sys, "platform", system)
    monkeypatch.setattr(platform, "machine", lambda: machine)
    assert config.browser_choice() == expected


@pytest.mark.parametrize("value", ["chrome", "chromium", " Chromium "])
def test_override(config, monkeypatch, value):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(platform, "machine", lambda: "aarch64")
    monkeypatch.setenv("CLAUDE_BLOG_NOTEBOOKLM_BROWSER", value)
    assert config.browser_choice() == value.strip().lower()


def test_unknown_override_is_ignored(config, monkeypatch):
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(platform, "machine", lambda: "x86_64")
    monkeypatch.setenv("CLAUDE_BLOG_NOTEBOOKLM_BROWSER", "firefox")
    assert config.browser_choice() == "chrome"


@pytest.mark.parametrize(("choice", "expected_channel"), [("chrome", "chrome"), ("chromium", None)])
def test_launcher_passes_channel_only_for_chrome(browser_utils, monkeypatch, tmp_path, choice, expected_channel):
    seen = {}

    class FakeContext:
        def add_cookies(self, cookies):
            pass

    def launch(**kwargs):
        seen.update(kwargs)
        return FakeContext()

    monkeypatch.setattr(browser_utils, "browser_choice", lambda: choice)
    fake = SimpleNamespace(chromium=SimpleNamespace(launch_persistent_context=launch))
    browser_utils.BrowserFactory.launch_persistent_context(fake, user_data_dir=str(tmp_path / "profile"))
    assert seen.get("channel") == expected_channel
