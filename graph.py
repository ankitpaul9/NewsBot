from typing import Optional, TypedDict

from langgraph.graph import END, StateGraph

import config
import formatting
from services import llm as llm_service
from services import news as news_service
from services import search as search_service


class GraphState(TypedDict, total=False):
    query: str
    category: str
    history: list
    search_query: str
    route: str
    news_items: list
    search_results: list
    answer: str
    error: Optional[str]
    demo: bool


def _format_history(history: list, limit: int = 6) -> str:
    if not history:
        return ""
    recent = history[-limit:]
    return "\n".join(f"{m['role']}: {m['content']}" for m in recent)


def router_node(state: GraphState) -> dict:
    query = state["query"]
    # Without an OpenAI key the LLM is unavailable, so skip classification and
    # default to news — which works key-less (demo data) and keeps the app usable.
    if not config.has_openai():
        return {"route": "news", "search_query": query}
    history = state.get("history") or []
    # Rewrite follow-ups into a standalone question so classification and web
    # search aren't crippled by elliptical phrasing ("what's the current price").
    standalone = llm_service.contextualize_query(query, history) if history else query
    route = llm_service.classify_query(standalone, category=state.get("category"))
    return {"route": route, "search_query": standalone}


def news_node(state: GraphState) -> dict:
    result = news_service.fetch_news(state.get("category", "technology"))
    answer = formatting.format_news(
        result["items"], state.get("category", "technology"), demo=result.get("demo", False)
    )
    return {
        "news_items": result["items"],
        "demo": result.get("demo", False),
        "error": result.get("error"),
        "answer": answer,
    }


def web_search_node(state: GraphState) -> dict:
    query = state.get("search_query") or state["query"]
    result = search_service.web_search(query)
    if result.get("error"):
        return {
            "search_results": [],
            "error": result["error"],
            "answer": "I couldn't reach web sources right now. Please try again shortly.",
        }
    if config.has_openai():
        answer = llm_service.synthesize_search(
            query, result["items"], history=_format_history(state.get("history"))
        )
    else:
        answer = formatting.format_search(result["items"])
    return {"search_results": result["items"], "answer": answer}


def general_node(state: GraphState) -> dict:
    answer = llm_service.answer_general(
        state["query"], history=_format_history(state.get("history"))
    )
    return {"answer": answer}


def respond_node(state: GraphState) -> dict:
    return {"answer": state.get("answer", "")}


def route_from_router(state: GraphState) -> str:
    return {
        "news": "news_node",
        "web_search": "web_search_node",
        "general": "general_node",
    }.get(state.get("route"), "general_node")


def after_news(state: GraphState) -> str:
    if state.get("error") or not state.get("news_items"):
        return "web_search_node"
    return "respond"


def build_graph():
    g = StateGraph(GraphState)
    g.add_node("router", router_node)
    g.add_node("news_node", news_node)
    g.add_node("web_search_node", web_search_node)
    g.add_node("general_node", general_node)
    g.add_node("respond", respond_node)

    g.set_entry_point("router")
    g.add_conditional_edges(
        "router",
        route_from_router,
        {
            "news_node": "news_node",
            "web_search_node": "web_search_node",
            "general_node": "general_node",
        },
    )
    g.add_conditional_edges(
        "news_node",
        after_news,
        {"web_search_node": "web_search_node", "respond": "respond"},
    )
    g.add_edge("web_search_node", "respond")
    g.add_edge("general_node", "respond")
    g.add_edge("respond", END)
    return g.compile()


_COMPILED = None


def run_turn(query: str, category: str = "technology", history: list = None) -> dict:
    global _COMPILED
    if _COMPILED is None:
        _COMPILED = build_graph()
    return _COMPILED.invoke(
        {"query": query, "category": category, "history": history or []}
    )
