# PriceRadarUA

Порівняння цін на питну воду в українських мережах (АТБ, Сільпо):
пошук товару, ціни різних мереж в одному місці, ціна за літр,
історія змін, три стани ціни (регулярна / звичайна знижка / івент).

> Навчальний курсовий проєкт. Повний опис, план розробки й контракти —
> у [`docs/PROJECT_MASTER.md`](docs/PROJECT_MASTER.md).

## Стек

| Шар | Технології |
|---|---|
| Backend | Python ≥3.13, FastAPI, Uvicorn, Pydantic v2, PyMongo (async) |
| Дані | MongoDB 8.0 (`mongo:8.0`) |
| Скрапери | aiohttp, BeautifulSoup4, tenacity, Playwright (fallback) |
| Домен | rapidfuzz, argon2-cffi, APScheduler, loguru |
| Frontend | Node.js ≥22 LTS, Vite + React + TypeScript |
| Dev / CI | pytest, ruff, httpx, respx; GitHub Actions; Docker Compose; Makefile |

## Вимоги до середовища

- Docker Desktop (або Docker Engine + Compose plugin)
- Python 3.13
- Node.js ≥22 LTS (знадобиться з Етапу 4)
- Git
- GNU Make (на Windows — через WSL або Git Bash)

## Квікстарт

```bash
# 1. Клонувати репозиторій
git clone <URL> price-radar-core
cd price-radar-core

# 2. Локальний .env (копія шаблону)
cp .env.example .env

# 3. Підняти MongoDB
make up          # або: docker compose up -d

# 4. Python-оточення
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

# 5. Перевірки
pytest
ruff check . && ruff format --check .