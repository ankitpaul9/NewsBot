import config


def test_has_openai_false_when_unset(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert config.has_openai() is False


def test_has_openai_true_when_set(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    assert config.has_openai() is True


def test_has_newsapi_reflects_env(monkeypatch):
    monkeypatch.delenv("NEWSAPI_API_KEY", raising=False)
    assert config.has_newsapi() is False
    monkeypatch.setenv("NEWSAPI_API_KEY", "abc")
    assert config.has_newsapi() is True


def test_model_default(monkeypatch):
    monkeypatch.delenv("OPENAI_MODEL", raising=False)
    assert config.openai_model() == "gpt-4o-mini"


def test_model_uses_env_when_set(monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "gpt-4o")
    assert config.openai_model() == "gpt-4o"
