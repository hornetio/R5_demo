from typing import Literal
from pydantic import BaseModel, ConfigDict


class Patch(BaseModel):
    """A small, typed edit to the release policy."""
    model_config = ConfigDict(extra="forbid", strict=True)
    aggregation: Literal["any", "all"]
    reject_empty: bool

    def code(self):
        guard = "bool(statuses) and " if self.reject_empty else ""
        return ('def can_release(statuses):\n'
                f'    return {guard}{self.aggregation}(s == "passed" for s in statuses)')

    def allows(self, statuses):
        if not statuses and self.reject_empty:
            return False
        aggregate = all if self.aggregation == "all" else any
        return aggregate(s == "passed" for s in statuses)


INITIAL = Patch(aggregation="any", reject_empty=False)
PARTIAL = Patch(aggregation="all", reject_empty=False)
REFERENCE = Patch(aggregation="all", reject_empty=True)
CASES = [
    ("Тесты упали", ["passed", "failed", "passed"], False),
    ("Всё прошло", ["passed"] * 3, True),
    ("В процессе", ["passed", "running", "passed"], False),
    ("Нет проверок", [], False),
    ("Одна проверка", ["passed"], True),
    ("Сборка упала", ["failed", "passed", "passed"], False),
    ("Пропуск", ["passed", "skipped", "passed"], False),
    ("Полный сбой", ["failed"] * 3, False),
]
TASK = "Релиз разрешён, только если есть хотя бы одна обязательная проверка и все проверки получили статус passed."


def check(patch):
    return [dict(label=name, inputs=inputs, expected=expected, got=got,
                 ok=got == expected)
            for name, inputs, expected in CASES
            for got in [patch.allows(inputs)]]


RETRY_PROMPT = 'Your policy failed the tests below. Do not repeat the same policy. The aggregation field controls how many checks must pass: any means at least one, all means every check. The release requires every check to pass and at least one check to exist. Keep the fields that are already correct. Return a corrected JSON policy.\n'


def initial_messages():
    return [
        dict(role="system", content="Return a JSON policy patch. aggregation selects any or all. reject_empty=true blocks deployments if there are no checks."),
        dict(role="user", content=TASK + "\nFix this policy:\n" + INITIAL.code())
    ]


def solve(ask, attempts, notify):
    messages = initial_messages()
    for i in range(1, attempts + 1):
        notify(dict(phase="Генерация", attempt=i))
        raw = ask(messages)
        try:
            patch = Patch.model_validate_json(raw)
        except ValueError:
            feedback = "Invalid JSON. Use aggregation (any/all) and reject_empty (boolean)."
            results = []
        else:
            results = check(patch)
            feedback = "\n".join(
                f"can_release({t['inputs']}) expected {t['expected']}, got {t['got']}"
                for t in results if not t["ok"])
        notify(dict(phase="Проверка", attempt=i, raw=raw, tests=results,
                    error=feedback, code=patch.code() if results else ""))
        if not feedback:
            return patch.code()
        messages.extend([dict(role="assistant", content=raw),
                         dict(role="user", content=RETRY_PROMPT + feedback)])
    return None
