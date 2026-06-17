from unittest.mock import patch

import graph


def test_after_news_falls_back_when_empty():
    assert graph.after_news({"news_items": [], "error": None}) == "web_search_node"


def test_after_news_falls_back_on_error():
    assert graph.after_news({"news_items": [{"title": "x"}], "error": "boom"}) == "web_search_node"


def test_after_news_responds_when_ok():
    assert graph.after_news({"news_items": [{"title": "x"}], "error": None}) == "respond"


def test_news_node_formats_items():
    fake = {"items": [{"title": "T", "url": "u", "description": "d", "source": "S"}], "demo": False, "error": None}
    with patch("graph.news_service.fetch_news", return_value=fake):
        out = graph.news_node({"query": "tech news", "category": "technology"})
    assert out["news_items"] == fake["items"]
    assert "Technology" in out["answer"]


def test_run_turn_news_path(monkeypatch):
    monkeypatch.setattr(graph.config, "has_openai", lambda: True)
    monkeypatch.setattr(graph.llm_service, "classify_query", lambda text, category=None, llm=None: "news")
    fake = {"items": [{"title": "T", "url": "u", "description": "d", "source": "S"}], "demo": True, "error": None}
    monkeypatch.setattr(graph.news_service, "fetch_news", lambda *a, **k: fake)
    state = graph.run_turn("show me tech news", category="technology")
    assert state["route"] == "news"
    assert "T" in state["answer"]


def test_run_turn_general_path(monkeypatch):
    monkeypatch.setattr(graph.config, "has_openai", lambda: True)
    monkeypatch.setattr(graph.llm_service, "classify_query", lambda text, category=None, llm=None: "general")
    monkeypatch.setattr(graph.llm_service, "answer_general", lambda text, **k: "An answer.")
    state = graph.run_turn("what is python?", category="technology")
    assert state["route"] == "general"
    assert state["answer"] == "An answer."


def test_run_turn_news_fallback_to_search(monkeypatch):
    monkeypatch.setattr(graph.config, "has_openai", lambda: True)
    monkeypatch.setattr(graph.llm_service, "classify_query", lambda text, category=None, llm=None: "news")
    monkeypatch.setattr(graph.news_service, "fetch_news", lambda *a, **k: {"items": [], "demo": False, "error": "down"})
    monkeypatch.setattr(graph.search_service, "web_search", lambda q, **k: {"items": [{"title": "R", "url": "u", "snippet": "s"}], "error": None})
    monkeypatch.setattr(graph.llm_service, "synthesize_search", lambda q, r, **k: "Synthesized [1].")
    state = graph.run_turn("latest tech news", category="technology")
    assert "Synthesized" in state["answer"]


def test_run_turn_routes_to_news_without_openai(monkeypatch):
    monkeypatch.setattr(graph.config, "has_openai", lambda: False)

    def _boom(*a, **k):  # classify_query must NOT be called without a key
        raise AssertionError("classify_query should not run without an OpenAI key")

    monkeypatch.setattr(graph.llm_service, "classify_query", _boom)
    monkeypatch.setattr(
        graph.news_service,
        "fetch_news",
        lambda *a, **k: {"items": [{"title": "T", "url": "u", "description": "d", "source": "S"}], "demo": True, "error": None},
    )
    state = graph.run_turn("hello there", category="technology")
    assert state["route"] == "news"
    assert "T" in state["answer"]


def test_general_node_passes_history_to_llm(monkeypatch):
    captured = {}

    def _answer(text, history="", **k):
        captured["history"] = history
        return "ok"

    monkeypatch.setattr(graph.llm_service, "answer_general", _answer)
    out = graph.general_node(
        {
            "query": "and what about its speed?",
            "history": [
                {"role": "user", "content": "Tell me about Python"},
                {"role": "assistant", "content": "Python is a language."},
            ],
        }
    )
    assert out["answer"] == "ok"
    assert "python" in captured["history"].lower()


def test_web_search_node_uses_contextualized_search_query(monkeypatch):
    monkeypatch.setattr(graph.config, "has_openai", lambda: True)
    captured = {}

    def _search(q, **k):
        captured["q"] = q
        return {"items": [{"title": "R", "url": "u", "snippet": "s"}], "error": None}

    monkeypatch.setattr(graph.search_service, "web_search", _search)
    monkeypatch.setattr(graph.llm_service, "synthesize_search", lambda q, r, **k: "answer")
    graph.web_search_node({"query": "current price", "search_query": "SpaceX current share price"})
    assert captured["q"] == "SpaceX current share price"


def test_run_turn_contextualizes_followup_for_search(monkeypatch):
    monkeypatch.setattr(graph.config, "has_openai", lambda: True)
    monkeypatch.setattr(graph.llm_service, "contextualize_query", lambda q, h, **k: "SpaceX current share price")
    monkeypatch.setattr(graph.llm_service, "classify_query", lambda text, category=None, llm=None: "web_search")
    captured = {}

    def _search(q, **k):
        captured["q"] = q
        return {"items": [{"title": "R", "url": "u", "snippet": "s"}], "error": None}

    monkeypatch.setattr(graph.search_service, "web_search", _search)
    monkeypatch.setattr(graph.llm_service, "synthesize_search", lambda q, r, **k: "Price answer")
    state = graph.run_turn(
        "what's the current price",
        category="technology",
        history=[
            {"role": "user", "content": "What's the latest on SpaceX IPO"},
            {"role": "assistant", "content": "SpaceX went public."},
        ],
    )
    assert captured["q"] == "SpaceX current share price"
    assert state["answer"] == "Price answer"
