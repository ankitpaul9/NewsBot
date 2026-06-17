from langchain_core.messages import HumanMessage, SystemMessage

import config

VALID_ROUTES = {"news", "general", "web_search"}

CLASSIFY_PROMPT = (
    "You are the router for NewsGenie. Classify the user's message into exactly "
    "one of these labels and reply with ONLY that single word:\n"
    "- news: the user wants current headlines about technology, finance, or sports\n"
    "- web_search: the user asks about a recent/real-time fact that needs the web "
    "(specific events, people, prices) but is not a general-knowledge question\n"
    "- general: greetings, definitions, explanations, or anything answerable from "
    "general knowledge\n"
    "Reply with one word: news, web_search, or general."
)


def get_llm(temperature: float = 0):
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(model=config.openai_model(), temperature=temperature)


def classify_query(text: str, category: str = None, llm=None) -> str:
    llm = llm or get_llm()
    system = CLASSIFY_PROMPT
    if category:
        system += (
            f"\n\nThe user currently has the '{category}' news category selected. "
            "If the message is a request to browse current headlines, prefer 'news'."
        )
    resp = llm.invoke(
        [SystemMessage(content=system), HumanMessage(content=text)]
    )
    route = (resp.content or "").strip().lower()
    return route if route in VALID_ROUTES else "general"


def contextualize_query(query: str, history: list, llm=None) -> str:
    """Rewrite a follow-up message into a standalone query using prior turns.

    Returns the original query unchanged when there is no history (no LLM call)."""
    if not history:
        return query
    llm = llm or get_llm()
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in history)
    system = (
        "Given the conversation history and the user's latest message, rewrite the "
        "latest message as a standalone, self-contained question that makes sense "
        "without the history. Resolve pronouns and implicit references (e.g. 'its "
        "price' -> the specific subject). Reply with ONLY the rewritten question."
    )
    human = f"Conversation:\n{convo}\n\nLatest message: {query}\n\nStandalone question:"
    resp = llm.invoke([SystemMessage(content=system), HumanMessage(content=human)])
    return (resp.content or "").strip() or query


def answer_general(text: str, history: str = "", llm=None) -> str:
    llm = llm or get_llm()
    system = (
        "You are NewsGenie, a helpful assistant. Answer clearly and concisely. "
        "If you are unsure or the question needs real-time data you don't have, say so."
    )
    content = f"{history}\n\nUser: {text}" if history else text
    resp = llm.invoke([SystemMessage(content=system), HumanMessage(content=content)])
    return resp.content


def synthesize_search(query: str, results: list, history: str = "", llm=None) -> str:
    llm = llm or get_llm()
    sources = "\n".join(
        f"[{i+1}] {r.get('title')} — {r.get('snippet')} ({r.get('url')})"
        for i, r in enumerate(results)
    )
    system = (
        "You are NewsGenie. Using ONLY the search results provided, answer the "
        "user's question and cite sources inline like [1], [2]. If the results do "
        "not answer it, say you could not find reliable information."
    )
    context = f"Conversation so far:\n{history}\n\n" if history else ""
    human = f"{context}Question: {query}\n\nSearch results:\n{sources}"
    resp = llm.invoke([SystemMessage(content=system), HumanMessage(content=human)])
    return resp.content
