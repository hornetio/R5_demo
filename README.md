# Release Lab | Python

**Generative AI in Software Development: Copilot and Beyond**

[Скачать презентацию в PDF](https://github.com/hornetio/R5_demo/raw/refs/heads/main/Emelyanov_CopilotAndBeyond_Presentation_261218_v9.pdf) · [Посмотреть на GitHub](./Emelyanov_CopilotAndBeyond_Presentation_261218_v9.pdf)

Как проверить, что агент исправил правило допуска к релизу? Здесь один локальный сервис моделирует CI, второй запускает Qwen2.5-Coder 1.5B через Ollama. Реального деплоя нет. Код и все тесты открыты. Ключи, подписки и GPU не нужны.

## Запуск

Установите [Docker Desktop](https://docs.docker.com/get-started/get-docker/) с Linux-контейнерами либо Docker Engine с Compose v2. Если у вас установлен Git, скачайте проект командами ниже. Можно также выбрать **Code → Download ZIP**, распаковать архив и открыть терминал в папке с compose.yaml.

~~~sh
git clone https://github.com/hornetio/R5_demo.git
cd R5_demo
~~~

 Команда docker version должна показывать Client и Server.

~~~sh
docker compose up -d --build
~~~

Откройте [localhost:8787](http://localhost:8787) и дождитесь «Модель готова». [Swagger UI](http://localhost:8787/docs) показывает API. Для первого запуска нужен интернет. Образы, Python-пакеты и веса модели (около 986 МБ) скачиваются отдельно. До выступления проверьте обе кнопки с моделью. Для повторного запуска без скачивания используйте docker compose stop и затем docker compose start. Не удаляйте том models.

Если порт занят старой версией, остановите её из её каталога или создайте .env со строкой LAB_PORT=8788 и откройте localhost:8788. При проблемах выполните docker compose logs --tail 60 lab ollama. Проверить наличие модели можно через docker compose exec ollama ollama list. Для остановки используйте docker compose down.

## Как провести эксперимент

1. При входе выберите «Тесты упали». Исходная функция разрешает релиз, так как один из этапов успешен. Выберите «Только all()» и сценарий «Нет проверок». Пустой список даёт True. В «Ручном эталоне» он блокирует выпуск.
2. «Один запрос» делает один вызов локальной модели и проверяет результат. Если ответ неверен, его видно в журнале. Запишите результат перед следующим запуском.
3. «Запустить агента» запускает новый независимый опыт. При первой ошибке агент передаёт модели список расхождений или ошибку формата. Максимум две попытки. Если всё верно сразу, повтор не нужен. Скорость и результат зависят от модели и компьютера.
4. «Учебный повтор без ИИ» подставляет два фиксированных ответа. Сначала 7/8, затем 8/8. Это демонстрация механизма, не измерение качества модели. Если нет Docker, откройте offline-example.html. В нём сохранены проверки и журнал этого повтора.
5. Переключайтесь между сценариями. Если получен успешный ответ, скачайте release.py и проверьте его вручную. «Сбросить» очищает результаты текущего запуска.

## Как это устроено

- Python 3.12 в Docker, FastAPI и Uvicorn обслуживают UI и REST. POST /run?mode=once, agent или replay запускает опыт. GET /state отдаёт статус, варианты кода и журнал. POST /reset сбрасывает состояние.
- В main.py официальный Python-клиент ollama передаёт запрос на /api/chat. Вызов client.chat получает JSON-схему из Patch.model_json_schema(). Варианты ответа ограничены двумя полями. Например, {"aggregation":"all","reject_empty":false}.
- В agent.py Pydantic проверяет типы и разрешённые значения. Модель выбирает правило и политику пустого списка. Приложение формирует Python-функцию по шаблону. Никакой текст от модели не выполняется через exec или eval. Это узкий агент с фиксированными действиями.
- Функция check проверяет поведение политики на восьми входах. Это проверки в памяти. pytest отдельно проверяет саму лабораторию. При каждой попытке агента pytest не запускается.
- Сервис хранит одну сессию в памяти. Он рассчитан на localhost и одного докладчика. Не публикуйте его на внешнем интерфейсе. Контейнер Ollama доступен только внутри Compose.

## Входы и ожидаемый результат

Все проверки обязательны. P означает passed, F означает failed, R означает running, S означает skipped.

| Вход | Разрешить релиз |
|---|---|
| P F P | Нет |
| P P P | Да |
| P R P | Нет |
| Пустой список | Нет |
| P | Да |
| F P P | Нет |
| P S P | Нет |
| F F F | Нет |

Исходная политика проходит 4/8, только all() проходит 7/8, явный запрет пустого списка с all() проходит 8/8. Измените CASES в agent.py, чтобы разобрать дополнительные комбинации. Для другого типа задачи измените TASK, Patch и CASES вместе.

## Запуск без Docker

Потребуются Python 3.12 или 3.13 и установленная Ollama для генерации. В виртуальном окружении выполните команды из этой папки.

~~~sh
python -m pip install -r requirements.txt
python -m pytest -q
python -m uvicorn main:app --host 127.0.0.1 --port 8787
~~~

Для демонстрации без Ollama перед запуском uvicorn задайте в PowerShell $env:DEMO_OFFLINE="1" либо в Bash export DEMO_OFFLINE=1. Останется доступен учебный повтор. Чтобы проверить контейнер, выполните docker compose exec lab python -m pytest -q -p no:cacheprovider.

## Источники

[FastAPI](https://fastapi.tiangolo.com/) · [Pydantic](https://docs.pydantic.dev/latest/) · [Ollama Python](https://github.com/ollama/ollama-python) · [Структурированные ответы](https://docs.ollama.com/capabilities/structured-outputs) · [pytest](https://docs.pytest.org/en/stable/how-to/parametrize.html) · [Qwen](https://ollama.com/library/qwen2.5-coder:1.5b)
