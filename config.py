import os

from dotenv import load_dotenv

load_dotenv()


def has_openai() -> bool:
    return bool(os.getenv("OPENAI_API_KEY"))


def has_newsapi() -> bool:
    return bool(os.getenv("NEWSAPI_API_KEY"))


def newsapi_key() -> str:
    return os.getenv("NEWSAPI_API_KEY") or ""


def openai_model() -> str:
    return os.getenv("OPENAI_MODEL") or "gpt-4o-mini"
