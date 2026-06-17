import formatting


def test_format_news_includes_title_and_link():
    items = [{"title": "Big news", "url": "https://ex.com", "description": "d", "source": "Reuters"}]
    out = formatting.format_news(items, "technology", demo=False)
    assert "Technology" in out
    assert "[Big news](https://ex.com)" in out
    assert "Reuters" in out


def test_format_news_demo_label():
    out = formatting.format_news([], "finance", demo=True)
    assert "demo data" in out.lower()


def test_format_news_empty():
    out = formatting.format_news([], "sports", demo=False)
    assert "no" in out.lower()


def test_format_search_lists_results():
    items = [{"title": "R1", "url": "https://a.com", "snippet": "s1"}]
    out = formatting.format_search(items)
    assert "[R1](https://a.com)" in out
    assert "s1" in out
