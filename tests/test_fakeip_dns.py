"""Fake-IP DNS translation (scripts/fakeip_dns.py) and the checks that use it.

Behind a fake-IP DNS proxy the system resolver answers with placeholders
from 198.18.0.0/15. These tests stub the system resolver and the
DNS-over-HTTPS query, so no test touches the network.
"""

from __future__ import annotations

import ast
import importlib.util
import socket
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import blog_preflight  # noqa: E402
import fakeip_dns  # noqa: E402
import generate_hero  # noqa: E402

PLACEHOLDER = "198.18.0.80"
COPIES = (
    ROOT / "scripts" / "fakeip_dns.py",
    ROOT / "skills" / "blog-google" / "scripts" / "fakeip_dns.py",
)


def _addrinfo(*ips: str, port: int = 443) -> list[tuple]:
    out = []
    for ip in ips:
        if ":" in ip:
            out.append((socket.AF_INET6, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (ip, port, 0, 0)))
        else:
            out.append((socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (ip, port)))
    return out


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    fakeip_dns.clear_cache()
    monkeypatch.delenv(fakeip_dns.RANGES_ENV, raising=False)
    monkeypatch.delenv(fakeip_dns.DOH_ENV, raising=False)
    yield
    fakeip_dns.clear_cache()


@pytest.fixture
def doh(monkeypatch):
    """Stub DoH answers keyed by ``(name, rr_type)``; a missing key means no answer."""
    answers: dict = {}
    monkeypatch.setattr(fakeip_dns, "_query_endpoint", lambda _url, name, rr: answers.get((name, rr)))
    return answers


@pytest.fixture
def fake_system_dns(monkeypatch):
    monkeypatch.setattr(socket, "getaddrinfo", lambda host, port, *a, **k: _addrinfo(PLACEHOLDER, port=port or 0))
    monkeypatch.setattr(socket, "gethostbyname", lambda host: PLACEHOLDER)


def test_vendored_copies_are_identical():
    texts = {path: path.read_bytes() for path in COPIES}
    assert len(set(texts.values())) == 1, "fakeip_dns.py copies differ: " + ", ".join(map(str, COPIES))


def test_answer_without_placeholder_is_unchanged(doh):
    results = _addrinfo("93.184.215.14")
    assert fakeip_dns.translate("example.com", results) == results


def test_placeholder_is_replaced_by_real_address(doh):
    doh[("example.com", 1)] = (60, ("104.20.23.154",))
    assert fakeip_dns.translate("example.com", _addrinfo(PLACEHOLDER))[0][4] == ("104.20.23.154", 443)


def test_no_resolver_answer_fails_closed(doh):
    with pytest.raises(socket.gaierror):
        fakeip_dns.translate("example.com", _addrinfo(PLACEHOLDER))


def test_translation_can_be_turned_off(monkeypatch, doh):
    monkeypatch.setenv(fakeip_dns.RANGES_ENV, "off")
    results = _addrinfo(PLACEHOLDER)
    assert fakeip_dns.translate("example.com", results) == results


# --- Gate 5 link checks (blog_preflight) ------------------------------------


def test_preflight_accepts_placeholder_backed_by_public_address(fake_system_dns, doh):
    doh[("example.com", 1)] = (60, ("104.20.23.154",))
    ok, reason, host, port, infos = blog_preflight._resolve_public_http_url("https://example.com/page")
    assert ok, reason
    assert [info[4][0] for info in infos] == ["104.20.23.154"]


def test_preflight_refuses_placeholder_backed_by_private_address(fake_system_dns, doh):
    doh[("intranet.example", 1)] = (60, ("192.168.10.20",))
    ok, reason, *_ = blog_preflight._resolve_public_http_url("https://intranet.example/")
    assert not ok
    assert "192.168.10.20" in reason


def test_preflight_refuses_placeholder_when_resolver_is_down(fake_system_dns, doh):
    ok, reason, *_ = blog_preflight._resolve_public_http_url("https://example.com/")
    assert not ok
    assert "DNS resolution failed" in reason


# --- Hero image fetches (generate_hero) -------------------------------------


def test_hero_accepts_placeholder_backed_by_public_address(fake_system_dns, doh):
    doh[("api.openverse.org", 1)] = (60, ("172.66.153.86",))
    ok, reason, _host, _port, infos = generate_hero._resolve_public_url("https://api.openverse.org/v1/images/")
    assert ok, reason
    assert infos[0][4][0] == "172.66.153.86"
    assert generate_hero._is_private_address("api.openverse.org") is False


def test_hero_refuses_placeholder_backed_by_private_address(fake_system_dns, doh):
    doh[("evil.example", 1)] = (60, ("127.0.0.1",))
    ok, _reason, *_ = generate_hero._resolve_public_url("https://evil.example/x.png")
    assert not ok
    assert generate_hero._is_private_address("evil.example") is True


# --- blog-google NLP page fetch ---------------------------------------------


def _load_nlp_analyze():
    scripts = ROOT / "skills" / "blog-google" / "scripts"
    sys.path.insert(0, str(scripts))
    spec = importlib.util.spec_from_file_location("nlp_analyze_under_test", scripts / "nlp_analyze.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_nlp_fetch_target_uses_real_address(fake_system_dns, doh):
    nlp = _load_nlp_analyze()
    nlp.fakeip_dns.clear_cache()
    nlp_doh = {("example.com", 1): (60, ("104.20.23.154",))}
    original = nlp.fakeip_dns._query_endpoint
    nlp.fakeip_dns._query_endpoint = lambda _url, name, rr: nlp_doh.get((name, rr))
    try:
        target = nlp._resolve_fetch_target("https://example.com/post")
    finally:
        nlp.fakeip_dns._query_endpoint = original
    assert "104.20.23.154" in target.addresses


# --- Gate 1 Openverse probe budget ------------------------------------------


@pytest.fixture
def probe_budget(monkeypatch):
    """Short budgets and a probe that answers after 0.3 s, recording its timeout."""
    monkeypatch.setattr(blog_preflight, "OPENVERSE_PROBE_TIMEOUT", 0.1)
    monkeypatch.setattr(blog_preflight, "OPENVERSE_PROBE_TIMEOUT_FAKE_IP", 2.0)
    seen = []

    def slow_probe(url, timeout):
        seen.append(timeout)
        time.sleep(0.3)
        return True

    monkeypatch.setattr(blog_preflight, "_openverse_probe_once", slow_probe)
    return seen


def test_probe_budget_extends_behind_fake_ip(monkeypatch, probe_budget):
    monkeypatch.setattr(blog_preflight, "_answers_with_fake_ip", lambda url: True)
    assert blog_preflight._openverse_reachable() is True
    assert probe_budget == [2.0]


def test_probe_budget_stays_short_without_fake_ip(monkeypatch, probe_budget):
    monkeypatch.setattr(blog_preflight, "_answers_with_fake_ip", lambda url: False)
    started = time.monotonic()
    assert blog_preflight._openverse_reachable() is False
    assert time.monotonic() - started < 0.3
    assert probe_budget == [0.1]


def test_explicit_probe_timeout_is_never_extended(monkeypatch, probe_budget):
    monkeypatch.setattr(blog_preflight, "_answers_with_fake_ip", lambda url: pytest.fail("checked a strict probe"))
    assert blog_preflight._openverse_reachable(timeout=0.1) is False


@pytest.mark.parametrize(("answer", "expected"), [(PLACEHOLDER, True), ("104.20.17.1", False)])
def test_fake_ip_answer_detection(monkeypatch, answer, expected):
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: _addrinfo(answer))
    assert blog_preflight._answers_with_fake_ip(blog_preflight.OPENVERSE_PROBE_URL) is expected


def test_fake_ip_detection_treats_lookup_errors_as_no(monkeypatch):
    def fail(*a, **k):
        raise socket.gaierror(socket.EAI_NONAME, "no such host")

    monkeypatch.setattr(socket, "getaddrinfo", fail)
    assert blog_preflight._answers_with_fake_ip(blog_preflight.OPENVERSE_PROBE_URL) is False


# --- Guard: every resolver call goes through the translation ----------------

RESOLVER_FUNCTIONS = {"getaddrinfo", "gethostbyname", "gethostbyname_ex"}
# Functions that must see the raw system answer: they detect placeholders.
RAW_ANSWER_READERS = {("scripts/blog_preflight.py", "_answers_with_fake_ip")}


def _is_attribute_call(node: ast.AST, owner: str, names: set[str]) -> bool:
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in names
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == owner
    )


def _untranslated_resolver_calls(path: Path) -> list[tuple[str, int]]:
    """(enclosing function, line) of each resolver call outside a fakeip_dns.translate() argument."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    translated = {
        id(arg)
        for node in ast.walk(tree)
        if _is_attribute_call(node, "fakeip_dns", {"translate"})
        for arg in node.args
    }
    found = []

    def visit(node: ast.AST, function: str) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            function = node.name
        if _is_attribute_call(node, "socket", RESOLVER_FUNCTIONS) and id(node) not in translated:
            found.append((function, node.lineno))
        if isinstance(node, ast.ImportFrom) and node.module == "socket" and any(
            alias.name in RESOLVER_FUNCTIONS for alias in node.names
        ):
            found.append((function, node.lineno))
        for child in ast.iter_child_nodes(node):
            visit(child, function)

    visit(tree, "<module>")
    return found


def test_every_resolver_call_goes_through_fakeip_translation():
    """A new resolver call site must translate fake-IP placeholders.

    Behind a fake-IP DNS proxy, an address check on a raw system answer
    refuses every host. Wrap the call the way the preflight link check does:
    fakeip_dns.translate(host, socket.getaddrinfo(...)).
    """
    paths = [*sorted((ROOT / "scripts").glob("*.py")), *sorted((ROOT / "skills").glob("*/scripts/*.py"))]
    offenders = {}
    for path in paths:
        if path.name == "fakeip_dns.py":
            continue
        rel = str(path.relative_to(ROOT))
        calls = [(fn, line) for fn, line in _untranslated_resolver_calls(path) if (rel, fn) not in RAW_ANSWER_READERS]
        if calls:
            offenders[rel] = calls
    assert not offenders, f"system resolver calls without fakeip_dns.translate(): {offenders}"
