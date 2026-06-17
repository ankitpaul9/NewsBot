from unittest.mock import MagicMock, patch

from services import news


def test_map_category_finance_to_business():
    assert news.map_category("finance") == "business"


def test_map_category_passthrough():
    assert news.map_category("technology") == "technology"
    assert news.map_category("sports") == "sports"


def test_map_category_unknown_defaults_technology():
    assert news.map_category("weather") == "technology"


def test_fetch_news_demo_when_no_key(monkeypatch):
    monkeypatch.delenv("NEWSAPI_API_KEY", raising=False)
    result = news.fetch_news("finance")
    assert result["demo"] is True
    assert result["error"] is None
    assert len(result["items"]) > 0
    assert "(demo data)" in result["items"][0]["title"]


def test_fetch_news_parses_articles(monkeypatch):
    monkeypatch.setenv("NEWSAPI_API_KEY", "key")
    fake = MagicMock()
    fake.raise_for_status = MagicMock()
    fake.json.return_value = {
        "articles": [
            {
                "title": "Chip stocks rally",
                "url": "https://ex.com/a",
                "description": "desc",
                "source": {"name": "Reuters"},
            }
        ]
    }
    with patch("services.news.requests.get", return_value=fake):
        result = news.fetch_news("technology")
    assert result["demo"] is False
    assert result["error"] is None
    assert result["items"][0] == {
        "title": "Chip stocks rally",
        "url": "https://ex.com/a",
        "description": "desc",
        "source": "Reuters",
    }


def test_fetch_news_handles_failure(monkeypatch):
    monkeypatch.setenv("NEWSAPI_API_KEY", "key")
    with patch("services.news.requests.get", side_effect=Exception("boom")):
        result = news.fetch_news("sports")
    assert result["items"] == []
    assert result["error"] == "boom"
