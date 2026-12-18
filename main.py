import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock, Thread

from typing import Literal
from pydantic import BaseModel, Field
from agent import RETRY_PROMPT, initial_messages
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from ollama import Client

from agent import INITIAL, PARTIAL, REFERENCE, TASK, Patch, solve, check

MODEL = os.getenv("MODEL", "qwen2.5-coder:1.5b")
client = Client(host=os.getenv("OLLAMA_URL", "http://127.0.0.1:11434"), timeout=240)
lock = Lock()


def base_state():
    return dict(model=MODEL, task=TASK, initial=check(INITIAL),
                original=INITIAL.code(), reference=REFERENCE.code(),
                refTests=check(REFERENCE), partial=PARTIAL.code(), partialTests=check(PARTIAL),
                ready=False, booting=False, busy=False, solution=None,
                log=[], status="Ожидание Ollama")


state = base_state()


def prepare():
    try:
        for i in range(45):
            try:
                available = [m.model for m in client.list().models]
                break
            except Exception:
                state["status"] = f"Подключение к Ollama · {i+1}"
                time.sleep(1)
        else:
            raise RuntimeError("Ollama недоступна")
        if MODEL not in available:
            state["status"] = "Загрузка весов"
            for row in client.pull(MODEL, stream=True):
                if row.total:
                    state["status"] = f"Загрузка · {100*(row.completed or 0)//row.total}%"
        state.update(ready=True, status="Модель готова")
    except Exception as exc:
        state.update(ready=False, status=str(exc)[:240])
    finally:
        state["booting"] = False


def ask(messages):
    response = client.chat(model=MODEL, messages=messages,
                           format=Patch.model_json_schema(),
                           options={"temperature": 0, "seed": 17, "num_ctx": 2048, "num_predict": 96})
    return response.message.content or ""


def execute(attempts, replay):
    canned = iter([PARTIAL, REFERENCE])

    def notify(event):
        state["log"] = state["log"] + [event]
        state["status"] = f"{event['phase']} · попытка {event['attempt']}"

    try:
        fn = (lambda _: next(canned).model_dump_json()) if replay else ask
        solution = solve(fn, attempts, notify)
        state.update(solution=solution, status=("Учебный повтор · без модели" if replay else
                     "Пройдены все тесты" if solution else "Проверка не пройдена"))
    except Exception as exc:
        state["status"] = str(exc)[:240]
    finally:
        state["busy"] = False


@asynccontextmanager
async def lifespan(app):
    if os.getenv("DEMO_OFFLINE") == "1":
        state.update(status="Учебный режим без модели")
    else:
        retry()
    yield


app = FastAPI(title="Release Lab", lifespan=lifespan)


@app.get("/", response_class=HTMLResponse)
def playground():
    return Path(__file__).with_name("playground.html").read_text(encoding="utf-8")


@app.get("/live", response_class=HTMLResponse)
def page():
    return Path(__file__).with_name("index.html").read_text(encoding="utf-8")


@app.get("/state")
def status():
    return state.copy()


@app.post("/retry")
def retry():
    with lock:
        if state["booting"] or state["busy"]:
            raise HTTPException(409)
        state.update(booting=True, ready=False)
        Thread(target=prepare, daemon=True).start()
    return {"ok": True}


@app.post("/run")
def run(mode: str = "agent"):
    """once: one model response. agent: retry once on failure. replay: no model."""
    if mode not in ("once", "agent", "replay"):
        raise HTTPException(400)
    with lock:
        if state["busy"] or (mode != "replay" and not state["ready"]):
            raise HTTPException(409)
        state.update(mode=mode, busy=True, solution=None, log=[])
        Thread(target=execute, args=(1 if mode == "once" else 2, mode == "replay"), daemon=True).start()
    return {"ok": True}


@app.post("/reset")
def reset():
    with lock:
        if state["busy"]:
            raise HTTPException(409)
        state.update(solution=None, mode="", log=[])
        if state["ready"]:
            state["status"] = "Модель готова"
    return {"ok": True}

class Experiment(BaseModel):
    mode: Literal["first", "case", "guided", "fail_only"]
    previous: str = Field(default="", max_length=1000)
    inputs: list[Literal["passed", "failed", "running", "skipped"]] = Field(
        default_factory=list, max_length=3
    )


@app.post("/experiment")
def experiment(request: Experiment):
    messages = initial_messages()
    if request.mode != "first":
        try:
            patch = Patch.model_validate_json(request.previous)
        except ValueError:
            raise HTTPException(422, "Нужна первая правка модели.")
        v = request.inputs
        expected = bool(v) and all(x == "passed" for x in v)
        got = patch.allows(v)
        if got == expected:
            raise HTTPException(422, "Выберите сценарий, на котором первая правка ошибается.")
        failure = f"can_release({v}) expected {expected}, got {got}"
        prompt = {
            "fail_only": "Tests failed. Fix the policy.",
            "case": "Correct the JSON policy based on this failed test:\n" + failure,
            "guided": RETRY_PROMPT + failure,
        }[request.mode]
        messages += [dict(role="assistant", content=request.previous), dict(role="user", content=prompt)]
    with lock:
        if not state["ready"] or state["busy"]:
            raise HTTPException(409, "Дождитесь готовности модели.")
        state["busy"] = True
    try:
        raw = ask(messages)
        result = Patch.model_validate_json(raw)
        return dict(raw=raw, code=result.code(), prompt=messages[-1]["content"], tests=check(result))
    except ValueError:
        raise HTTPException(502, "Ответ не соответствует схеме. Повторите запрос.")
    except Exception:
        raise HTTPException(503, "Ошибка Ollama. Проверьте подключение и повторите запрос.")
    finally:
        state["busy"] = False
