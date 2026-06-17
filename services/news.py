import requests

import config

NEWSAPI_URL = "https://newsapi.org/v2/top-headlines"

CATEGORY_MAP = {
    "technology": "technology",
    "finance": "business",
    "sports": "sports",
}


def map_category(category: str) -> str:
    return CATEGORY_MAP.get((category or "").lower(), "technology")


def _mock_headlines(category: str):
    return [
        {
            "title": f"Sample {category} headline {i} (demo data)",
            "url": "https://example.com/demo",
            "description": f"Placeholder {category} story shown because no NEWSAPI_API_KEY is set.",
            "source": "Demo Source",
        }
        for i in range(1, 4)
    ]


def fetch_news(category: str, page_size: int = 5, timeout: int = 10) -> dict:
    if not config.has_newsapi():
        return {"items": _mock_headlines(category), "demo": True, "error": None}
    try:
        resp = requests.get(
            NEWSAPI_URL,
            params={
                "category": map_category(category),
                "country": "us",
                "pageSize": page_size,
                "apiKey": config.newsapi_key(),
            },
            timeout=timeout,
        )
        resp.raise_for_status()
        articles = resp.json().get("articles", [])
        items = [
            {
                "title": a.get("title"),
                "url": a.get("url"),
                "description": a.get("description"),
                "source": (a.get("source") or {}).get("name"),
            }
            for a in articles
        ]
        return {"items": items, "demo": False, "error": None}
    except Exception as exc:
        return {"items": [], "demo": False, "error": str(exc)}
