def format_news(items: list, category: str, demo: bool = False) -> str:
    title = (category or "news").title()
    header = f"### Latest {title} News" + (" (demo data)" if demo else "")
    if not items:
        return f"{header}\n\nNo headlines available right now."
    lines = [header]
    for it in items:
        if not it.get("title"):
            continue
        link = f"[{it['title']}]({it['url']})" if it.get("url") else it["title"]
        src = f" — *{it['source']}*" if it.get("source") else ""
        lines.append(f"- **{link}**{src}")
        if it.get("description"):
            lines.append(f"  - {it['description']}")
    return "\n".join(lines)


def format_search(items: list) -> str:
    if not items:
        return "No web results found."
    lines = ["### Web results"]
    for it in items:
        if not it.get("title"):
            continue
        link = f"[{it['title']}]({it['url']})" if it.get("url") else it["title"]
        lines.append(f"- **{link}**")
        if it.get("snippet"):
            lines.append(f"  - {it['snippet']}")
    return "\n".join(lines)
