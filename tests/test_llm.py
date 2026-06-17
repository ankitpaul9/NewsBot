from unittest.mock import MagicMock

from services import llm


def _fake_llm(reply: str):
    fake = MagicMock()
    fake.invoke.return_value = MagicMock(content=reply)
    return fake


def test_classify_valid_route():
    assert llm.classify_query("latest tech news", llm=_fake_llm("news")) == "news"


def test_classify_normalizes_case_and_whitespace():
    assert llm.classify_query("hi", llm=_fake_llm("  General \n")) == "general"


def test_classify_invalid_defaults_general():
    assert llm.classify_query("hi", llm=_fake_llm("banana")) == "general"


def test_answer_general_returns_text():
    out = llm.answer_general("what is python?", llm=_fake_llm("Python is a language."))
    assert out == "Python is a language."


def test_synthesize_search_returns_text():
    results = [{"title": "T", "url": "u", "snippet": "s"}]
    out = llm.synthesize_search("q", results, llm=_fake_llm("Summary with [1]."))
    assert out == "Summary with [1]."


def test_classify_passes_category_hint_into_prompt():
    captured = {}

    fake = MagicMock()

    def _invoke(messages):
        captured["system"] = messages[0].content
        return MagicMock(content="news")

    fake.invoke.side_effect = _invoke
    assert llm.classify_query("show headlines", category="sports", llm=fake) == "news"
    assert "sports" in captured["system"]


def test_contextualize_query_no_history_returns_original():
    # No history: must not require an LLM at all.
    assert llm.contextualize_query("hello", [], llm=None) == "hello"


def test_contextualize_query_rewrites_followup_with_history():
    history = [
        {"role": "user", "content": "What's the latest on SpaceX IPO"},
        {"role": "assistant", "content": "SpaceX recently went public."},
    ]
    out = llm.contextualize_query(
        "what's the current price",
        history,
        llm=_fake_llm("What is the current SpaceX share price?"),
    )
    assert out == "What is the current SpaceX share price?"
