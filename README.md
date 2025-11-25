# PR Reviewer Assignment Service
Тестовое задание Backend, Авито, Осень 2025

Сервис для управления командами, пользователями и автоматического назначения ревьюверов для Pull Request’ов.

---

## Изменения относительно ТЗ

- Использован `snake_case` в API вместо некоторых мест (createdAt, ...).

---

## Функциональность

- Создание команд и пользователей
- Создание PR с автоматическим назначением 0-2 ревьюверов
- Идемпотентный merge PR
- Переназначение ревьювера
- Массовая деактивация пользователей команды с корректным обновлением PR
- Статистика по PR
- Swagger UI + OpenAPI

---

## Структура проекта

```
app/
│── api/
│── core/
│── crud/
│── db/
│── models/
│── schemas/
│── main.py
migrations/
Dockerfile
docker-compose.yml
.env.example
pyproject.toml
```

---

## Подготовка окружения

Проект использует `.env.example` как стандартный конфигурационный файл.
При сборке Dockerfile автоматически копирует его в `.env`, поэтому
никакие ручные настройки окружения не требуются.


~~Создать `.env` из шаблона:~~ - испугался, что это является ручной настройкой, поэтому так делать не надо. Оставил для информации

```bash
cp .env.example .env
```

`.env`:

```env
DB_USERNAME=root
DB_PASSWORD=root
DB_HOST=db
DB_PORT=3306
DB_NAME=avito_db
```


---

## Запуск через Docker

```bash
docker compose up --build
```

Действия при старте:

1. Поднимается MySQL
2. Автоматически создаётся база
3. Применяются Alembic-миграции
4. Стартует FastAPI на `0.0.0.0:8080`

Swagger UI:

```
http://localhost:8080/docs
```

---

## Локальный запуск (без Docker)

```bash
uv sync --all-groups
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8080
```

---

## Миграции

Создать миграцию:

```bash
uv run alembic revision --autogenerate -m "message"
```

Применить миграции:

```bash
uv run alembic upgrade head
```

---

## Тесты

```bash
pytest .
```

(используется SQLite in-memory)

---

## Используемые технологии

- Python 3.14
- FastAPI
- SQLAlchemy 2.0
- Alembic
- MySQL 8
- Docker
- Pydantic v2
- uv (dependency manager)

## Конфигурация линтера (ruff)
```
[tool.ruff.lint]
select = ["ALL"]
ignore = [
    "D", "FIX", "RUF", "TD", "COM812", "S101", "ERA001", "PLR2004",
    "E501", "T201", "S113", "S104", "TC001", "G004", "TC002", "UP047",
    "EM102", "C901", "FBT002", "FBT003", "TC003", "TC006", "TRY301"
]
isort.split-on-trailing-comma = false

[tool.ruff.lint.per-file-ignores]
"scripts/*.py" = ["INP001"]
"alembic/**" = ["INP001"]
"tests/**" = ["ANN201", "ARG001"]
```

## Возникшие проблемы и их решения
### 2. Подключение к базе в Docker (`localhost` vs `db`)
Локально приложение подключалось к MySQL через `DB_HOST=localhost`, что в Docker привело к ошибке
`Can't connect to MySQL server on 'localhost'`:
внутри контейнера localhost указывает на сам контейнер, а не на сервис БД.

**Решение:** в `.env` указать:
```env
DB_HOST=db
```
и копировать `.env` в Docker-образ, так как приложение читает файл через `pydantic-settings`.

---

### 3. Конфликт порта 3306 (локальный MySQL)
Docker выдавал ошибку при запуске: `ports are not available: 3306 is already in use`
Локальный MySQL занимал этот порт.

**Решение:** остановить локальную службу :)

---

### 4. Пользователь базы данных
MySQL-образ по умолчанию использует root. Создание отдельного пользователя не являлось частью ТЗ и не давало преимуществ.

**Решение:** оставить root + пароль из `.env`.