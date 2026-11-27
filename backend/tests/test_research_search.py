"""DuckDuckGo snippet lookup used by company research. No network."""

import sys
import types

from services import research


def _install_ddgs(monkeypatch, text):
    class _DDGS:
        def text(self, query, max_results=5):
            return text(query, max_results)

    module = types.ModuleType("ddgs")
    module.DDGS = _DDGS
    monkeypatch.setitem(sys.modules, "ddgs", module)


def test_search_returns_body_or_title_strings(monkeypatch):
    """Callers join these snippets as text, so hits must not stay dicts."""
    seen = {}

    def text(query, max_results=5):
        seen["query"] = query
        seen["max_results"] = max_results
        return [
            {"body": "coding round", "title": "ignored"},
            {"body": "", "title": "title only"},
            {"title": "no body key"},
        ]

    _install_ddgs(monkeypatch, text)

    assert research._search("acme interview", max_results=2) == [
        "coding round",
        "title only",
        "no body key",
    ]
    assert seen == {"query": "acme interview", "max_results": 2}


def test_search_returns_empty_list_when_lookup_fails(monkeypatch):
    def text(query, max_results=5):
        raise RuntimeError("offline")

    _install_ddgs(monkeypatch, text)

    assert research._search("acme") == []
