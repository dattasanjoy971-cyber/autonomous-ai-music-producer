from aamp.webapp import _authorized


def test_access_token_is_required(monkeypatch):
    monkeypatch.setenv("AAMP_WEB_TOKEN", "secret-token")
    assert _authorized("secret-token")
    assert not _authorized("wrong-token")
    assert not _authorized(None)


def test_access_token_is_disabled_without_server_configuration(monkeypatch):
    monkeypatch.delenv("AAMP_WEB_TOKEN", raising=False)
    assert not _authorized("anything")
