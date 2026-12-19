import importlib
import sys


class DummyCursor:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, query, params=None):
        self.last_query = query
        self.last_params = params

    def fetchone(self):
        return (1,)

    def fetchall(self):
        return []


class DummyConn:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def cursor(self, cursor_factory=None):
        return DummyCursor()


def test_health(monkeypatch):
    monkeypatch.setenv("DB_HOST", "localhost")
    sys.modules.pop("app", None)
    app_mod = importlib.import_module("app")
    client = app_mod.app.test_client()
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_add_note_mock_db(monkeypatch):
    sys.modules.pop("app", None)
    app_mod = importlib.import_module("app")
    monkeypatch.setattr(app_mod, "get_conn", lambda: DummyConn())
    client = app_mod.app.test_client()
    resp = client.post("/notes", json={"title": "Тест", "body": "Проверка"})
    assert resp.status_code == 201
    assert resp.get_json()["id"] == 1
