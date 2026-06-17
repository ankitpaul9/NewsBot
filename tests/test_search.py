from unittest.mock import MagicMock, patch

from services import search


def test_web_search_maps_fields():
    fake_ddgs = MagicMock()
    fake_ddgs.__enter__.return_value.text.return_value = [
        {"title": "T", "href": "https://ex.com", "body": "snippet"}
    ]
    with patch("services.search.DDGS", return_value=fake_ddgs):
        result = search.web_search("ai news")
    assert result["error"] is None
    assert result["items"][0] == {
        "title": "T",
        "url": "https://ex.com",
        "snippet": "snippet",
    }


def test_web_search_handles_failure():
    with patch("services.search.DDGS", side_effect=Exception("net down")):
        result = search.web_search("ai news")
    assert result["items"] == []
    assert result["error"] == "net down"
