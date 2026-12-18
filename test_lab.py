from fastapi.testclient import TestClient
import pytest
from pydantic import ValidationError
import main
from agent import INITIAL, PARTIAL, REFERENCE, CASES, Patch, check, solve


@pytest.mark.parametrize("label,inputs,expected", CASES)
def test_release(label, inputs, expected):
    assert REFERENCE.allows(inputs) is expected


def test_results():
    assert [sum(t["ok"] for t in check(p)) for p in (INITIAL, PARTIAL, REFERENCE)] == [4, 7, 8]


def test_schema():
    with pytest.raises(ValidationError):
        Patch.model_validate_json('{"aggregation":"exec","reject_empty":true}')


def test_retry():
    events = []
    def ask(messages):
        if len(messages) == 2:
            return PARTIAL.model_dump_json()
        assert "can_release([])" in messages[-1]["content"]
        return REFERENCE.model_dump_json()
    assert solve(ask, 1, events.append) is None
    assert solve(ask, 2, events.append) == REFERENCE.code()
    assert solve(lambda _: "bad", 2, events.append) is None


def test_web(monkeypatch):
    import time
    monkeypatch.setenv("DEMO_OFFLINE", "1")
    monkeypatch.setattr(main, "state", main.base_state())
    with TestClient(main.app) as web:
        assert "Release Lab" in web.get("/").text
        assert "release.py" in web.get("/live").text
        assert web.post("/run?mode=once").status_code == 409
        for mode in ("replay", "once", "agent"):
            if mode != "replay":
                main.state["ready"] = True
                replies = iter([PARTIAL, REFERENCE])
                monkeypatch.setattr(main, "ask", lambda _:next(replies).model_dump_json())
            assert web.post("/run?mode="+mode).status_code == 200
            for _ in range(100):
                state=web.get("/state").json()
                if not state["busy"]:
                    break
                time.sleep(.01)
            assert bool(state["solution"]) == (mode != "once")
            assert len(state["log"]) == (2 if mode=="once" else 4)
            assert web.post("/reset").status_code == 200

def test_real_sdk_mock_transport(monkeypatch):
    import json
    import httpx
    from ollama import Client
    calls = []
    def respond(req):
        assert req.url.path == "/api/chat"
        body = json.loads(req.content)
        assert body["format"]["properties"]["aggregation"]["enum"] == ["any", "all"]
        calls.append(body)
        reply = PARTIAL if len(calls)==1 else REFERENCE
        return httpx.Response(200, json={"model":main.MODEL, "done":True,
             "message":{"role":"assistant", "content":reply.model_dump_json()}})
    monkeypatch.setattr(main, "client", Client(host="http://localhost:11434",
                         transport=httpx.MockTransport(respond), trust_env=False))
    assert solve(main.ask, 2, lambda event:None) == REFERENCE.code()
    assert "can_release([])" in calls[1]["messages"][-1]["content"]


def test_playground(monkeypatch):
    monkeypatch.setenv("DEMO_OFFLINE", "1")
    monkeypatch.setattr(main, "state", main.base_state())
    calls = []
    replies = iter([Patch(aggregation="any", reject_empty=True), PARTIAL, REFERENCE])

    def reply(msg):
        calls.append(msg)
        return next(replies).model_dump_json()

    monkeypatch.setattr(main, "ask", reply)
    with TestClient(main.app) as app:
        assert "Получить правку Qwen" in app.get("/").text
        assert app.post("/experiment", json={"mode": "first"}).status_code == 409
        main.state["ready"] = True
        first = app.post("/experiment", json={"mode": "first"}).json()
        assert sum(t["ok"] for t in first["tests"]) == 4
        body = dict(previous=first["raw"], mode="case", inputs=["passed", "failed"])
        assert app.post("/experiment", json={**body, "inputs": ["passed"]}).status_code == 422
        assert app.post("/experiment", json={**body, "inputs": ["invalid"]}).status_code == 422
        a = app.post("/experiment", json=body).json()
        b = app.post("/experiment", json={**body, "mode": "guided"}).json()
        assert "['passed', 'failed']" in a["prompt"]
        assert sum(t["ok"] for t in a["tests"]) == 7
        assert all(t["ok"] for t in b["tests"])
        assert calls[1][2]["content"] == calls[2][2]["content"] == first["raw"]
        assert not main.state["busy"]
