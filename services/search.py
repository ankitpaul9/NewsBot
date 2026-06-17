from ddgs import DDGS


def web_search(query: str, max_results: int = 5) -> dict:
    try:
        with DDGS() as ddgs:
            raw = list(ddgs.text(query, max_results=max_results))
        items = [
            {
                "title": r.get("title"),
                "url": r.get("href"),
                "snippet": r.get("body"),
            }
            for r in raw
        ]
        return {"items": items, "error": None}
    except Exception as exc:
        return {"items": [], "error": str(exc)}
