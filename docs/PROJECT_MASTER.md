# PriceRadarUA — головний документ проєкту

> **Легенда:** - [x] виконано · - [ ] не виконано (задачі) · ✅ виконано (етап) · 🟡 частково · ⬜ не розпочато · ❓ на узгодженні

---

## Зміст

- [1. Про проєкт](#1-про-проєкт)
- [2. Команда й ролі](#2-команда-й-ролі)
- [3. Стек і архітектура](#3-стек-і-архітектура)
- [4. Дані й контракти](#4-дані-й-контракти)
- [5. API-контракт](#5-api-контракт)
- [6. Вимоги (етика, безпека, алерти, бекапи, тести, CI)](#6-вимоги-етика-безпека-алерти-бекапи-тести-ci)
- [7. План розробки](#7-план-розробки)
  - [7.1. Фази](#71-фази)
  - [7.2. Етапи (0–10)](#72-етапи-010)
  - [7.3. Етап 0 — Підготовка середовища](#73-етап-0--підготовка-середовища)
  - [7.4. Етап 1 — Каркас бекенду + скрапер АТБ](#74-етап-1--каркас-бекенду--скрапер-атб)
  - [7.5. Етап 2 — Нормалізація + MongoDB](#75-етап-2--нормалізація--mongodb)
  - [7.6. Етап 3 — Скрапер Сільпо + метчинг](#76-етап-3--скрапер-сільпо--метчинг)
  - [7.7. Етап 4 — Публічний API + перший фронтенд](#77-етап-4--публічний-api--перший-фронтенд)
  - [7.8. Етап 5 — Вся категорія + rematch + CLI + golden](#78-етап-5--вся-категорія--rematch--cli--golden)
  - [7.9. Етап 6 — Адмінка: auth + API + UI](#79-етап-6--адмінка-auth--api--ui)
  - [7.10. Етап 7 — Черга + worker + scheduler](#710-етап-7--черга--worker--scheduler)
  - [7.11. Етап 8 — Тести, фікстури, CI](#711-етап-8--тести-фікстури-ci)
  - [7.12. Етап 9 — Алерти, бекапи, health](#712-етап-9--алерти-бекапи-health)
  - [7.13. Етап 10 — Seed, документація, демо](#713-етап-10--seed-документація-демо)
- [8. Порядок виконання](#8-порядок-виконання)
- [9. Definition of Done](#9-definition-of-done)
- [10. Ризики й план реагування](#10-ризики-й-план-реагування)
- [11. Що ріжемо](#11-що-ріжемо)
- [12. Журнал рішень](#12-журнал-рішень)
- [13. Відкриті питання](#13-відкриті-питання)
- [14. Додатки](#14-додатки)


---

## 1. Про проєкт

**PriceRadarUA** — веб-додаток для звичайного покупця в українських магазинах: знайти товар, побачити ціни різних мереж в одному місці й зрозуміти, де дешевше, з урахуванням базової ціни, звичайної знижки та спеціальних акцій («івент цін»).

- **Статус:** навчальний курсовий проєкт із захистом (прототип робочого продукту) з перспективою дополірування до продакшну й додавання нових мереж.
- **Головна мета:** робоча інфраструктура, яка в реальних умовах показує проєкт у роботі: готовий додаток, де можна знайти товар X, подивитися ціни в підтримуваних мережах і порівняти їх.
- **Мережі на старті:** АТБ і Сільпо. АТБ — статичний HTML; Сільпо — складніший (API або Playwright fallback).
- **Категорія MVP:** напої → **питна вода**; обсяги **0,5 / 1 / 1,5 / 2 л**. Газована / негазована / смаки та різні обсяги — **різні товари**, які між собою не зіставляються.
- **Ідентичність товару:** бренд + назва/лінійка + обсяг + варіант. Якщо даних не вистачає — fallback-метчинг і ручне рев'ю, а не автоматичне відкидання.
- **Ціна за літр:** ключова фіча й обов'язкова для товарів із розібраним обсягом. Три взаємовиключні стани ціни: `regular` (сірий), `discount` (червоний + перекреслена базова), `event` (зелений + перекреслена базова).
- **Користувацькі сценарії (S1–S4):**
  - **S1:** каталог → пошук «Моршинська» → картка → ціни АТБ/Сільпо → ціна за літр → графік → «Купити».
  - **S2:** графік історії за 7 днів із маркерами знижок/івентів.
  - **S3:** каталог без пошуку: фільтри й сортування за ціною / ціною за літр.
  - **S4:** адмін логіниться, бачить чергу рев'ю, підтверджує пару, бачить прогони, запускає ручний збір.
- **Обмеження:** VPS/домен/проксі на старті немає; етика збору (robots.txt, ≤1 запит/2 с на домен, ≤2 паралельних HTTP, вікно 01:00–06:00 Europe/Kyiv, User-Agent, backoff на 403/429, без CAPTCHA/обходу авторизації, лише публічний каталог, проксі — опційний режим); golden dataset і `make eval-matching` обов'язкові; coverage-гейт ≥70% — backlog, не критерій.

---

## 2. Команда й ролі

| Нік | Ім'я (Telegram) | Роль у проєкті | Навички |
|---|---|---|---|
| **І** | Ілля (@khaoc2205) | Скрапінг (усі скрапери), черга / worker / scheduler, DevOps / CI, бекапи, алерти | **Потужно:** Python (Aiogram), скрейпінг (URL, Proxy), Docker, ООП/SOLID. **Середньо:** GitHub, криптографія, адміністрування ПЗ, управління проєктами, коментарі/docstrings. **Слабко:** WEB (HTML, JS, CSS), Java. **Пічалька:** PHP, БД (MongoDB, Neo4j). |
| **Є** | Євген (@Wasp42bratyha) | Схема MongoDB, нормалізація, метчинг, golden dataset | **Потужно:** БД (MongoDB, Neo4j), Python, Java. **Середньо:** GitHub, Docker, ООП. **Слабко:** WEB (HTML, JS, CSS), адміністрування ПЗ, управління проєктами. **Пічалька:** PHP, коментарі/docstrings. |
| **Д-я** | Даня (@daniil48474) | Публічний API, авторизація, адмін-API | **Потужно:** WEB (HTML, CSS, JS), БД, створення API, Python, ООП. **Середньо:** Java, криптографія (в API). **Слабко:** коментарі, GitHub. **Пічалька:** PHP, Docker. |
| **Д-о** | Дмитро (@dzalozhkov) | React-фронт і адмін-UI | **Потужно:** WEB (HTML, CSS, JS), ООП. **Середньо:** Java, React, PHP, БД, оформлення/презентації. **Слабко:** криптографія, API, GitHub, Python. **Пічалька:** Docker. |
| Тести | усі | Власник модуля пише тести на свій модуль | — |

---

## 3. Стек і архітектура

### Стек і версії

| Шар | Технології та версії |
|---|---|
| Backend | Python `>=3.13`; FastAPI `>=0.115,<1`; Uvicorn `[standard]>=0.32,<1`; Pydantic `>=2.9,<3`; pydantic-settings `>=2.6,<3` |
| Дані | MongoDB `8.0` (`mongo:8.0`), PyMongo `>=4.10,<5` (async API) |
| Скрапери | aiohttp `>=3.11,<4`; BeautifulSoup4 `>=4.12,<5`; tenacity `>=9.0,<10`; Playwright `>=1.49,<2` (fallback) |
| Домен/сервіси | rapidfuzz `>=3.11,<4`; argon2-cffi `>=23,<25`; APScheduler `>=3.11,<4`; loguru `>=0.7,<1` |
| Dev/тести | pytest `>=8,<9`; pytest-asyncio `>=0.24,<1`; httpx `>=0.28,<1`; respx `>=0.21,<1`; ruff `>=0.8,<1` |
| Frontend | Node.js >=22 LTS; Vite + React + TypeScript (створюється на Етапі 4); recharts, zod; eslint, prettier, vitest, @testing-library/react, jsdom — точні версії фіксуються під час створення |
| Інфраструктура | Docker Compose; GitHub Actions CI; Makefile; Nginx/VPS — за планом пізніше |
| Конфіг інструментів | hatchling (пакет `app`), pytest `testpaths=["tests"]`, `pythonpath=["."]`, ruff `line-length=100`, `target-version="py313"`, правила `E, F, I, B, UP` |

### Архітектура

```text
                    ┌──────────────────┐
                    │  scheduler       │  APScheduler, 01:00 Europe/Kyiv
                    │  (контейнер)     │  лише створює scrape_tasks
                    └────────┬─────────┘
                             │ enqueue
                             ▼
                    ┌──────────────────┐
                    │  scrape_tasks    │  черга в MongoDB
                    └────────┬─────────┘
                             │ find_one_and_update
                             ▼
   ┌─────────────┐   raw/   ┌──────────────┐   ┌───────────────┐
   │  worker     │─────────▶│  normalizer  │──▶│  store_items  │
   │  (контейнер)│          └──────┬───────┘   └───────┬───────┘
   │ BaseScraper │                 │                   │
   │  ATB/Silpo  │                 ▼                   ▼
   └─────────────┘          ┌──────────────┐   ┌───────────────┐
                            │   matcher    │──▶│   products    │
                            └──────────────┘   └───────┬───────┘
                                                       ▼
                                               ┌───────────────┐
                                               │price_snapshots│
                                               └───────┬───────┘
                                                       │ read-only
                                               ┌───────▼───────┐
                                               │  FastAPI      │
                                               └───────┬───────┘
                                                       ▼
                                               ┌───────────────┐
                                               │ React SPA     │
                                               │ + Admin       │
                                               └───────────────┘
```

**Контейнери (docker compose):** на Етапі 0 — лише `mongo`; на Етапі 4 API (FastAPI) запускається локально (`uvicorn`, порт 8000); контейнери `api`, `worker` і `scheduler` (з `backend/Dockerfile`) — на Етапі 7; `web` (React build → Nginx) і `nginx` (reverse proxy) — на Етапі 8.

### Структура репозиторію (повне дерево)

```text
price-radar-core/
├── backend/
│   ├── app/
│   │   ├── __init__.py                      # Етап 0
│   │   ├── main.py                          # Етап 4: FastAPI, request_id, CORS, роутери /api/v1
│   │   ├── api/
│   │   │   ├── deps.py                      # Етап 4
│   │   │   ├── errors.py                    # Етап 4: єдиний конверт помилок
│   │   │   └── v1/
│   │   │       ├── products.py              # Етап 4
│   │   │       ├── offers.py                # Етап 4
│   │   │       ├── history.py               # Етап 4
│   │   │       ├── dictionaries.py          # Етап 4
│   │   │       ├── health.py                # Етап 4; розширення — Етап 9
│   │   │       └── admin/
│   │   │           ├── auth.py              # Етап 6
│   │   │           ├── runs.py              # Етап 6
│   │   │           ├── matches.py           # Етап 6
│   │   │           ├── store_items.py       # Етап 6
│   │   │           ├── catalog.py           # Етап 6
│   │   │           └── alerts.py            # Етап 6 (якщо не зроблено — Етап 9)
│   │   ├── core/
│   │   │   ├── config.py                    # Етап 1
│   │   │   ├── db.py                        # Етап 2
│   │   │   ├── logging.py                   # Етап 7
│   │   │   ├── security.py                  # Етап 6
│   │   │   └── rate_limit.py                # Етап 6
│   │   ├── models/                          # Етап 4: Pydantic-схеми API
│   │   ├── domain/
│   │   │   ├── normalization.py             # Етап 2
│   │   │   ├── pricing.py                   # Етап 2
│   │   │   ├── matching.py                  # Етап 3
│   │   │   └── canonical_name.py            # Етап 3
│   │   ├── scrapers/
│   │   │   ├── base.py                      # Етап 1
│   │   │   ├── http_client.py               # Етап 1
│   │   │   ├── robots.py                    # Етап 1
│   │   │   ├── atb.py                       # Етап 1; зняття фільтра бренду — Етап 5
│   │   │   └── silpo.py                     # Етап 3; зняття фільтра бренду — Етап 5
│   │   ├── services/
│   │   │   ├── writer.py                    # Етап 2
│   │   │   ├── matcher.py                   # Етап 3
│   │   │   ├── stats.py                     # Етап 3
│   │   │   ├── queue.py                     # Етап 7
│   │   │   ├── runner.py                    # Етап 7
│   │   │   ├── alerts.py                    # Етап 9
│   │   │   └── backup.py                    # Етап 9
│   │   ├── worker.py                        # Етап 7; розширення (алерти) — Етап 9
│   │   └── scheduler.py                     # Етап 7; розширення — Етап 9
│   ├── tests/
│   │   ├── unit/
│   │   │   ├── test_smoke.py                # Етап 0
│   │   │   ├── test_normalization.py        # Етап 2; розширення — Етап 8
│   │   │   ├── test_matching.py             # Етап 3; розширення — Етап 8
│   │   │   ├── test_pricing.py              # Етап 8
│   │   │   └── test_canonical_name.py       # Етап 8
│   │   ├── contract/
│   │   │   ├── test_atb_parser.py           # Етап 8
│   │   │   └── test_silpo_parser.py         # Етап 8
│   │   ├── integration/
│   │   │   ├── test_idempotency.py          # Етап 8
│   │   │   └── test_queue.py                # Етап 8
│   │   └── api/
│   │       ├── test_products.py             # Етап 8
│   │       └── test_auth.py                 # Етап 8
│   ├── fixtures/
│   │   ├── .gitkeep                         # Етап 0: заглушка каталогу
│   │   ├── atb/                             # Етап 1: HTML-фікстури
│   │   ├── silpo/                           # Етап 3: HTML/JSON-фікстури
│   │   └── golden/                          # Етап 5: JSONL golden dataset
│   ├── scripts/
│   │   ├── .gitkeep                         # Етап 0: заглушка каталогу
│   │   ├── scrape_atb.py                    # Етап 1; оновлення (writer/снапшоти) — Етап 2
│   │   ├── init_db.py                       # Етап 2
│   │   ├── scrape_silpo.py                  # Етап 3
│   │   ├── run_pipeline.py                  # Етап 5
│   │   ├── rematch.py                       # Етап 5
│   │   ├── eval_matching.py                 # Етап 5
│   │   ├── create_admin.py                  # Етап 6
│   │   ├── backup.py                        # Етап 9
│   │   └── seed.py                          # Етап 10
│   ├── Dockerfile                           # Етап 7: образ бекенду для api, worker, scheduler
│   └── pyproject.toml                       # Етап 0
├── frontend/
│   ├── .gitkeep                             # Етап 0: заглушка каталогу
│   ├── package.json                         # Етап 4
│   ├── vite.config.ts                       # Етап 4: проксі /api → http://localhost:8000
│   ├── Dockerfile                           # Етап 8: multi-stage build → Nginx
│   └── src/
│       ├── main.tsx                         # Етап 4
│       ├── api/
│       │   └── client.ts                    # Етап 4; адмін-запити — Етап 6
│       ├── pages/
│       │   ├── CatalogPage.tsx              # Етап 4
│       │   ├── ProductPage.tsx              # Етап 4
│       │   ├── AdminLoginPage.tsx           # Етап 6
│       │   ├── AdminMatchesPage.tsx         # Етап 6
│       │   ├── AdminRunsPage.tsx            # Етап 6
│       │   └── AdminAlertsPage.tsx          # Етап 9
│       ├── components/                      # Етап 4
│       ├── hooks/                           # Етап 4
│       └── **/*.test.tsx                    # Етап 8: Vitest + Testing Library
├── data/
│   └── raw/{store_slug}/{YYYY-MM-DD}/{run_id}.json   # сирі дані (Етап 1+); у git не комітяться
├── nginx/
│   └── default.conf                         # Етап 8: reverse proxy (/api → api:8000, / → web + SPA try_files)
├── docker-compose.yml                       # Етап 0: mongo; Етап 7: api, worker, scheduler; Етап 8: web, nginx
├── .env.example                             # Етап 0
├── .gitignore                               # Етап 0
├── Makefile                                 # Етап 0 (базові цілі); Етап 1: scrape-atb; Етап 5: rematch, eval-matching; Етап 10: seed
├── README.md                                # Етап 0; оновлення — Етап 10
├── .github/
│   └── workflows/
│       └── ci.yml                           # Етап 0: job backend; Етап 4: job frontend; Етап 8: job docker
└── docs/
    ├── PROJECT_MASTER.md                    # єдине актуальне джерело правди
    ├── ARCHITECTURE.md                      # Етап 10
    ├── ADR/                                 # Етап 10
    └── RUNBOOK.md                           # Етап 9–10
```

> Це єдине джерело правди щодо структури репозиторію: кожен файл і етап його появи. Таблиці «Файли етапу» в §7 — вибірка з цього дерева. Не комітяться: `backend/.venv/`, `.env`, `data/raw/`.

### Конфігурація `.env.example` (14 полів)

| Поле | Значення за замовчуванням / призначення |
|---|---|
| `MONGO_URI` | `mongodb://localhost:27017` |
| `MONGO_DB` | `price_radar` |
| `USER_AGENT` | `PriceRadarUA/0.1 (student project; +https://github.com/PriceRadarUA/price-radar-core)` |
| `RATE_LIMIT_SECONDS` | `2.0` (≤1 запит / 2 с на домен) |
| `MAX_CONCURRENCY` | `2` (≤2 паралельних HTTP) |
| `USE_PROXY` | `false` (опційний bool-режим; не для обходу лімітів) |
| `PROXY_URL` | порожньо |
| `SESSION_TTL_HOURS` | `12` (TTL адмін-сесії) |
| `COOKIE_SECURE` | `false` (dev; у проді — `true`) |
| `ADMIN_EMAIL` | `admin@example.com` |
| `ADMIN_PASSWORD` | порожньо (лише локально для `create_admin`/`seed`; у проді — порожньо) |
| `RAW_DIR` | `data/raw` (шлях від кореня репо) |
| `CORS_ORIGINS` | `http://localhost:5173` |
| `ENV` | `dev` |

`.env` не комітиться (у `.gitignore`); у репо — лише `.env.example`.

### Цілі Makefile

| Ціль | Команда / призначення |
|---|---|
| `up` | `docker compose up -d` |
| `down` | `docker compose down` |
| `logs` | `docker compose logs -f` |
| `test` | `cd backend && python -m pytest` |
| `lint` | `cd backend && ruff check . && ruff format --check .` |
| `seed` | `cd backend && python -m scripts.seed` |
| `rematch` | `cd backend && python -m scripts.rematch` |
| `eval-matching` | `cd backend && python -m scripts.eval_matching` |
| `scrape-atb` | `cd backend && python -m scripts.scrape_atb` |

Цілі `seed`, `rematch`, `eval-matching` реально запрацюють після відповідних етапів; далі цілі додаються за планом.

---

## 4. Дані й контракти

### Колекції MongoDB, індекси, інваріанти

| Колекція | Ключові поля | Індекси | Інваріанти / правила |
|---|---|---|---|
| `stores` | `slug`, `name`, `base_url`, `enabled`, `rate_limit_rps`, `use_proxy` | `unique(slug)` | Мережі `atb`, `silpo`; `enabled` керує плануванням |
| `categories` | `slug`, `name`, `store_category_map` | — | `drinking_water` з мапою зовнішніх ID мереж |
| `store_items` | `store_id`, `category_id`, `external_id`, `name_raw`, `name_norm`, `brand`, `line`, `pack_size`, `pack_unit`, `variant`, `is_private_label`, `url`, `image_url`, `is_active`, `in_stock`, `price_kind`, `regular_price_kop`, `discount_price_kop`, `event_price_kop`, `current_price_kop`, `unit_price_kop`, `first_seen`, `last_seen`, `updated_at` | `unique(store_id, external_id)`, `name_norm`, `(store_id, is_active)`, `(brand, pack_size, variant)` | `pack_unit` — лише `l` або `kg`; `variant` — `still` / `sparkling` / `flavored:<smth>`; `price_kind` — `regular` / `discount` / `event`; `is_promo == (price_kind != "regular")` (похідне, не окреме джерело істини) |
| `products` | `canonical_name`, `brand`, `line`, `pack_size`, `pack_unit`, `variant`, `category_id`, `name_norm`, `search_ngrams`, `offers_count`, `best_offer`, `updated_at` | `name_norm`, `category_id`, `brand`, `search_ngrams` (multikey) | Канонічна назва: `{бренд} {лінійка} {варіант} {обсяг}`; агрегати оновлює лише `recompute_product_stats(product_id)` |
| `product_matches` | `store_item_id`, `candidate_store_item_id`, `product_id`, `score`, `method`, `fallback`, `matched_fields`, `status`, `reviewed_by`, `reviewed_at`, `created_at`, `updated_at` | `unique(store_item_id, candidate_store_item_id)`, `(status, score)`, `(product_id, status)`, `(store_item_id, status)` | `product_id` nullable; `method` — `hard` / `fallback`; `status` — `auto` / `review` / `approved` / `rejected`; кілька `review`-кандидатів на один `store_item` дозволені |
| `price_snapshots` | `product_id`, `store_id`, `store_item_id`, `run_id`, `date`, `captured_at`, `regular_price_kop`, `discount_price_kop`, `event_price_kop`, `price_kind`, `unit_price_kop`, `unit`, `currency` | `unique(run_id, store_item_id)`, `(product_id, date)`, `(store_id, date)` | Append-only; `product_id` nullable (null, поки товар не зматчено); `currency` = `UAH`; `unit` = `l` / `kg`; повторний запуск із тим самим `run_id` дублів не створює |
| `scrape_runs` | `store_id`, `task_id`, `date`, `started_at`, `finished_at`, `status`, `items_found`, `items_new`, `snapshots_written`, `http_requests`, `errors` | — | Один запуск = один `store_id`; 1 задача = 1 `run_id` = 1 `scrape_run`; `status`: `running` / `success` / `partial` / `failed` |
| `scrape_tasks` | `type`, `store_id`, `category_id`, `priority`, `status`, `attempts`, `max_attempts`, `next_attempt_at`, `created_at`, `started_at`, `finished_at`, `run_id`, `error` | `(status, priority, created_at)`, `(status, next_attempt_at)` | Задача = `(store_id, category_id)`; повний запуск = N задач (по задачі на мережу); `type` = `scrape` / `recompute`; `priority`: `1` — ручний, `2` — нічний; `status`: `pending` / `running` / `success` / `partial` / `failed` / `cancelled`; `attempts` до 3; `run_id` записується при старті й перевикористовується при retry |
| `admin_users` | `email`, `password_hash`, `role`, `failed_attempts`, `locked_until` | `unique(email)` | Паролі — Argon2id; роль `admin` на старті |
| `admin_sessions` | `user_id`, `session_id`, `expires_at`, `created_at`, `user_agent`, `ip` | `unique(session_id)`, TTL(`expires_at`) | Непрозорий (випадковий) токен; TTL із `SESSION_TTL_HOURS` (default 12) |
| `alerts` | `type`, `store_id`, `payload`, `sent_at` | — | Запис обов'язковий навіть якщо Telegram-доставка не вдалася |

### Нормалізація, ціни, метчинг, історія (контракти)

- **Одиниці:** `parse_pack("1,5 л") → (1.5, "l")`, `parse_pack("900 г") → (0.9, "kg")`; сирі одиниці при парсингу — `g`, `kg`, `ml`, `l`; нормалізований `pack_unit` — лише `l | kg` (`ml → l`, `g → kg`). `compute_unit_price(price_kop, pack_size) = round(price_kop / pack_size)` копійок за л/кг.
- **Нормалізація назви:** lower, пробіли, лапки, `ї/і`, дефіси (правило фіксується в коді); `parse_variant`: `негазована → still`, `газована → sparkling`, смак/лимон → `flavored:<smth>`; `parse_brand` — за відомими брендами.
- **Ціни:** `regular_price_kop` зберігається завжди; `price_kind` взаємовиключний (`regular` / `discount` / `event`); `current_price_kop` — відповідне активне поле; `is_promo == (price_kind != "regular")`.
- **Метчинг:** `hard_match(a, b)`: `brand`, `pack_size`, `variant`; якщо поле є в обох і не рівне → `mismatch`; якщо якесь поле відсутнє хоч в одного (і немає mismatch) → `missing`; усі три присутні й рівні → `match`.
  - `mismatch` → reject (скор `0.0`); `match` → fuzzy `rapidfuzz.token_sort_ratio` на `residual` (назва без бренду/обсягу/варіанту) / 100.0; `missing` → fallback fuzzy за `name_norm`, **ніколи не auto**.
  - `classify(score, fallback)`: fallback → `review` при `≥0.80`, інакше `reject`; не fallback → `auto` при `≥0.95`, `review` при `0.80–0.95`, `reject` при `<0.80`.
  - Кандидати: активні `store_items` інших мереж тієї ж категорії; hard-гілка — індекс `(brand, pack_size, variant)`; fallback — fuzzy top-N.
  - `auto` → створити/знайти `product`, виставити `product_id`; `review` → `product_id = null`; `reject` → пару не створювати/не пропонувати.
  - **Approve:** створити/знайти `product`, виставити `product_id`, `status="approved"`, `reviewed_by`, `reviewed_at`; інші `review`-пари того ж `store_item_id` → `rejected`.
  - **Rematch:** обробляє `store_items`, що не мають жодного `auto`/`approved`; пари `rejected`/`approved`/`auto` пропускає (не пропонує повторно); наявні `review`-пари перераховує/оновлює; кілька `review`-кандидатів дозволені.
- **Історія:** денний канонічний снапшот = останній `captured_at` за дату (`latest wins`); кілька снапшотів на день можливі; пропущені дні не заповнюються синтетикою (графік інтерполює візуально). History фільтрує снапшоти за `product_id`: снапшоти з `product_id = null` (період до появи метчингу / незматчені) в історію товару не входять; окремого backfill у MVP немає (не є частиною `recompute`).
- **`recompute` (окремий `type` задачі):** перерахунок нормалізації `store_items` з `name_raw`, метчингу, `unit_price_kop`, агрегатів `products.offers_count`/`best_offer` з наявних даних; `price_snapshots` **не змінює** (append-only). Нові снапшоти — лише через `scrape`.
- **Агрегати `products`:** `recompute_product_stats(product_id)` — єдина функція; `offers_count` = кількість активних (`is_active`) `store_items` зі статусом match `auto`/`approved`; `best_offer` = мінімальна актуальна ціна (`current_price_kop`) серед `in_stock` + `store_id`, `price_kind`, `date`; `null`, якщо немає `in_stock`. Виклики: кінець runner, approve/reject, `PATCH /admin/store-items/{id}`, `rematch`.
- **Пошук:** `products.search_ngrams` (масив) + multikey-індекс; `q` нормалізується й екранується, сирим у `$regex` не вставляється; «характеристики» на старті не шукаються; Meilisearch — пізніше без зміни API.

До Етапу 5 `scrape_run` створюють безпосередньо CLI-скрипти `scrape_atb.py` / `scrape_silpo.py` (підтримують опційний `--run-id` для ідемпотентних перезапусків)

---

## 5. API-контракт

**Префікс:** `/api/v1`; публічні ендпоінти read-only без авторизації; адмінські — `/api/v1/admin/...` із cookie-сесією.

### Публічні

| Метод і шлях | Призначення / параметри |
|---|---|
| `GET /api/v1/products` | Пошук, фільтри, сортування, пагінація: `q`, `store`, `brand`, `pack_size`, `variant`, `price_min`, `price_max`, `in_stock`, `sort`, `page`, `limit`. Фільтр `category` у публічний MVP **не входить** (одна категорія). `q` шукає по `products.search_ngrams`; сортування: `price`, `unit_price`, `name`, `updated_at` + вторинний ключ `_id` |
| `GET /api/v1/products/{id}` | Картка товару: `id`, `canonical_name`, `brand`, `pack`, `best_offer`, `top_offers` (до 3 найдешевших), `image_url`, `price_kind`; 404, якщо немає |
| `GET /api/v1/products/{id}/offers` | Офери по мережах: `price_kop`, `regular_price_kop`, `is_promo`, `price_kind`, `unit_price_kop`, `in_stock`, `url`; кнопка «Купити» (`target="_blank" rel="noopener nofollow"`) |
| `GET /api/v1/products/{id}/history?from=&to=` | Історія: `from`/`to` — бізнес-дати `YYYY-MM-DD` у `Europe/Kyiv`; публічно ≤30 днів (більше — 422; невалідні дати — 422); точки по мережах; денний канонічний снапшот; пропущені дні не заповнюються; фільтр за `product_id` |
| `GET /api/v1/categories` | Довідник категорій |
| `GET /api/v1/stores` | Довідник мереж |
| `GET /api/v1/health` | Стан системи: перевірка Mongo + останній прогін по мережах (розширюється на Етапі 9) |
| `GET /api/v1/meta/last-run` | `{atb: {...}, silpo: {...}}` — останній `scrape_run` по мережі |

### Адмінські (`/api/v1/admin/...`, cookie-сесія)

| Метод і шлях | Призначення / правила |
|---|---|
| `POST /admin/auth/login` | Email/пароль; rate limit 5 спроб/хв на IP; після 5 невдалих — `locked_until = now + 15 хв`; ставить cookie `session_id` (HttpOnly) + `csrf_token` (не HttpOnly) |
| `POST /admin/auth/logout` | Видалити сесію, очистити cookie; CSRF перевіряється |
| `GET /admin/runs` | Список `scrape_runs` із пагінацією |
| `POST /admin/runs` | **Завжди з авторизацією** (без cookie → 401); body `{store?, category?, type=scrape|recompute}`; створює `pending`-задачі `scrape_tasks` (`(store_id, category_id)`, повний запуск = N задач) і повертає `task_id`; `pending` виконує worker з Етапу 7 |
| `GET /admin/runs/{id}` | Деталі прогону |
| `GET /admin/products/{id}/history` | Історія за весь час (без обмеження 30 днів) |
| `GET /admin/matches?status=review&page=&limit=` | Черга рев'ю: список пар зі скором, назвами з обох мереж, `matched_fields`, `method`/`fallback` |
| `POST /admin/matches/{id}/approve` | Створити/знайти `product`, `product_id`, `status="approved"`, `reviewed_by`, `reviewed_at`; інші `review`-пари того ж `store_item_id` → `rejected`; викликати `recompute_product_stats(product_id)` |
| `POST /admin/matches/{id}/reject` | `status="rejected"`, `reviewed_by`, `reviewed_at` |
| `PATCH /admin/store-items/{id}` | Редагувати `brand`, `pack_size`, `pack_unit`, `variant`; після зміни → `rematch` для item і `recompute_product_stats(product_id)` |
| `PATCH /admin/stores/{id}`, `PATCH /admin/categories/{id}` | Увімкнути/вимкнути (`enabled`) |
| `GET /admin/alerts` | Перегляд алертів/помилок |

### Загальні правила API

- **Пагінація:** `page` (default 1), `limit` (default 20, max 100); відповідь `{items, total, page, limit}`; `total` — після фільтрів; невалідні параметри → 422; порожня сторінка → 200 з `items: []`; стабільне сортування з вторинним ключем.
- **Помилки:** єдиний конверт `{code, message, details, request_id}` для **всіх** помилок, включно з 422 (`VALIDATION_FAILED` + `details` по полях), `HTTPException` (404/405) та 429 (`RATE_LIMITED` + заголовок `Retry-After`). `request_id` генерується middleware й повертається в усіх помилках; 500 — загальне повідомлення клієнту, повний стек лише в логах. Невалідний `ObjectId` у шляху → 404; невалідні query-параметри → 422. `code` — стабільний машинний код англійською, `message` — українською.
- **Авторизація:** серверні сесії в MongoDB (`admin_sessions`, TTL); cookie `session_id` — `HttpOnly`, `csrf_token` — не `HttpOnly`, `SameSite=Lax`, `Secure` за `COOKIE_SECURE`; CSRF (double-submit `X-CSRF-Token` проти cookie) не застосовується до логіну, застосовується до logout та інших небезпечних методів; JWT не використовуємо на старті; роль `admin` одна.
- **Відображення цін:** три стани — `regular` (сірий), `discount` (червоний + перекреслена базова), `event` (зелений + перекреслена базова); одночасно червона й зелена не показуються. У списку — до топ-3 найдешевших пропозицій, діапазон цін, бейдж акції, зображення; ціна за літр — лише в картці; бейдж «тільки в цій мережі» прибрано повністю (просто показуємо одну мережу й ціну).

---

## 6. Вимоги (етика, безпека, алерти, бекапи, тести, CI)

### Етика й правила збору

- Повага до `robots.txt`: `can_fetch(url, user_agent)` перевіряється перед стартом скрапера.
- ≤1 запит / 2 с на домен; ≤2 паралельних HTTP; вікно збору **01:00–06:00 Europe/Kyiv**.
- `User-Agent` з ідентифікацією проєкту: `PriceRadarUA/0.1 (student project; +https://github.com/PriceRadarUA/price-radar-core)`.
- На 403/429 — експоненційний backoff → **стоп по магазину на ніч** → алерт; без агресивних ретраїв.
- Без CAPTCHA та обходу авторизації; лише публічний каталог, без персональних даних.
- Проксі — опційний bool-режим (`USE_PROXY`, за замовчуванням `false`), не для перевищення лімітів; вмикати лише за потреби.
- Сирі відповіді зберігаються в `data/raw/{store_slug}/{YYYY-MM-DD}/{run_id}.json`.

### Безпека адмінки

- Серверні сесії в MongoDB: `admin_sessions` (`unique(session_id)`, TTL `expires_at`), TTL із `SESSION_TTL_HOURS` (default 12).
- Паролі — Argon2id (`argon2-cffi`); `admin_users` з `unique(email)`; одна роль `admin` на старті; кілька адмін-акаунтів у БД, щоб у рев'ю було видно `reviewed_by`.
- Cookie: `session_id` — `HttpOnly`; `csrf_token` — не `HttpOnly`; `SameSite=Lax`; `Secure` за `COOKIE_SECURE` (dev `false`).
- CSRF: double-submit токен (`X-CSRF-Token` проти cookie `csrf_token`) для logout та інших небезпечних методів (`POST/PATCH/DELETE`); до логіну CSRF не застосовується.
- Rate limit `/admin/login`: 5 спроб/хв на IP; lockout: 5 невдалих спроб → `locked_until = now + 15 хв`.
- Публічні ендпоінти — без cookie; адмінські — без cookie 401 (403 за потреби). JWT/refresh-токени, 2FA, окремі ролі `reviewer`/`moderator` — backlog.
- `.env` не комітиться; `.env.example` містить лише шаблони; бекапи не включають `.env`.

### Алерти й моніторинг

- Події-тригери: `run_failed` (падіння прогону), `store_blocked` (403/429), `sku_anomaly` (падіння ціни >20%), `run_overdue` (нічний прогін не завершився до 06:00), `empty_result` (порожній результат), `matching_anomaly` (аномалія метчингу).
- Запис у колекцію `alerts` (`type`, `store_id`, `payload`, `sent_at`) — **обов'язковий**.
- Структуровані логи з `run_id` та `request_id` — обов'язкові; health-ендпоінт `/api/v1/health` і `/api/v1/meta/last-run` — обов'язкові.

### Бекапи й відновлення

- Бекап: **БД + сирі дані + конфіги** (`.env.example`, не `.env`), **перед кожним нічним прогоном** (у scheduler о 00:50).
- `mongodump` → `backups/{YYYY-MM-DD}/db/`; копіювати `data/raw/` і `.env.example`; retention — 7 днів (видаляти старші папки).
- Відновлення на чистій машині обов'язково перевірити на практиці: підняти Mongo, `mongorestore`, запустити API, переконатися, що дані на місці; задокументувати в `docs/RUNBOOK.md`.
- Місце зберігання — відкрите питання (цільове рішення: гібрид локально + хмара; конкретний провайдер не вибрано). RPO/RTO не фіксуємо.

### Тестування й CI

- **Блокуючі перевірки CI:** `ruff check` + `ruff format --check`; `pytest` (unit + contract + integration + API); `eslint` + `tsc --noEmit`; `vitest run`; `docker compose build`. Contract-тести парсерів — лише на фікстурах у репо, не на живих сайтах. Фікстури ATB/Silpo обов'язкові в репо.
- **Обов'язкові тести:** нормалізація, ціни, метчинг, канонічна назва, черга (атомарне захоплення, retry), auth/CSRF, ідемпотентність (двічі прогнати writer з тим самим `run_id` — кількість `store_items`/`price_snapshots` не змінилася), API (пагінація, 404/422, 429 + `Retry-After`, порожня сторінка, невалідний `ObjectId` → 404), frontend (каталог, картка, три стани цін, графік <2 точок, форма логіну, кнопки approve/reject).
- **Integration-тести:** лише Mongo service container у CI; локально — контейнер/окрема тестова БД; без in-memory заглушок Mongo.
- **Неблокуче, але видиме:** `make eval-matching` (precision/recall на golden dataset, артефакт/лог), `pip-audit`/`npm audit`, E2E smoke на `main`.
- **Backlog:** coverage-гейт ≥70% (не критерій; `pytest-cov` не обов'язковий), mutation testing, навантажувальні тести в CI, повний E2E на кожен PR.
- **CI-workflow:** Етап 0 — лише job `backend` (`ruff check`, `ruff format --check`, `pytest`, `working-directory: backend`); job `frontend` — з Етапу 4; job `docker` (`docker compose build`) — на Етапі 8; service container `mongo` для integration-тестів; `make eval-matching` — неблокуче, але видиме. PR із навмисно зламаним тестом має падати; PR блокується при помилці.
- **Golden dataset:** 100 позитивних + 100 негативних пар на старті (ціль — 300; JSONL у `backend/fixtures/golden/`), обов'язково «схожі, але різні» негативи (інший обсяг, газована vs негазована, схожі бренди); `make eval-matching` — precision ≥0.90 на auto-зоні.

---

## 7. План розробки

### 7.1. Фази

| Фаза | Назва | Етапи | Суть |
|---|---|---|---|
| 0 | Підготовка | Етап 0 | Середовище, репозиторій, Mongo, каркас |
| 1 | Ядро даних | Етапи 1–3 | Скрапери ATB/Сільпо, нормалізація, MongoDB, метчинг |
| 2 | Продукт | Етапи 4–5 | Публічний API, перший фронтенд, вся категорія, CLI, golden dataset |
| 3 | Адмінка й автоматизація | Етапи 6–7 | Auth/API/UI адмінки, черга, worker, scheduler |
| 4 | Надійність і реліз | Етапи 8–10 | Тести/CI, алерти/бекапи/health, seed/документація/демо |

### 7.2. Етапи (0–10)

| Етап | Назва | Статус | Власник | Залежить від | Гейт |
|---|---|---|---|---|---|
| 0 | Підготовка середовища | ⬜ | усі / І | — | `docker compose up -d` → Mongo; `pytest` + `ruff`; `git status` чистий |
| 1 | Каркас бекенду + скрапер АТБ | ⬜ | І | 0 | `python -m scripts.scrape_atb` → `data/raw/atb/{date}/{run_id}.json`, ≥5 товарів Моршинської |
| 2 | Нормалізація + MongoDB | ⬜ | Є | 1 | `pack_size=1.5`, `pack_unit=l`, `variant=still`; повторний запуск без дублів |
| 3 | Скрапер Сільпо + метчинг | ⬜ | І (3.1–3.2), Є (3.3) | 1 (Сільпо), 2 | ≥10 товарів бренду `offers_count=2`; `auto` і `review`; тайм-бокс → fallback |
| 4 | Публічний API + перший фронтенд | ⬜ | Д-я (4.1–4.2), Д-о (4.3) | 2, 3 | S1+S2 у браузері: пошук, картка, 2 мережі, ціна/л, графік |
| 5 | Вся категорія + rematch + CLI + golden | ⬜ | Є (5.2, 5.4), І (5.1, 5.3) | 3, 4 | ≥100 `products`, ≥30 з `offers_count≥2`; `eval-matching` precision ≥0.90 |
| 6 | Адмінка: auth + API + UI | ⬜ | Д-я (6.1–6.2), Д-о (6.3) | 4, 5 | логін; approve/reject (`reviewed_by/at`; інші `review`→`rejected`); `POST /admin/runs` з cookie→`pending`, без cookie→401 |
| 7 | Черга + worker + scheduler | ⬜ | І | 3, 4, 6.2.1 | `docker compose up` → `api`+`worker`+`scheduler`; нічні о 01:00; retry з тим самим `run_id`; статуси `running`/`success`/`partial`/`failed` |
| 8 | Тести, фікстури, CI | ⬜ | власник модуля + І | 4–7 | CI зелений; PR блокується; критичні модулі; coverage не критерій |
| 9 | Алерти, бекапи, health | ⬜ | І (9.1–9.2), Д-я (9.3) | 6, 7 | збій→`alerts`+лог (Telegram якщо налаштовано); бекап відновлено; `/health` |
| 10 | Seed, документація, демо | ⬜ | усі | 1–9 | DoD; демо з нуля ≤15 хв; S1–S4 |

### 7.3. Етап 0 — Підготовка середовища

**Фаза 0 · Статус: ⬜ · Власник: усі / І · Залежить від: —**

**Мета:** робоче середовище, репозиторій і Mongo готові; `pytest`, `ruff`, `docker compose` працюють.

**Гейт:** `docker compose up -d` піднімає Mongo; `pytest` і `ruff` проходять; `git status` чистий; структура репо на місці.

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/pyproject.toml` | Метадані, залежності, hatchling, пакет `app`, pytest `testpaths=["tests"]` / `pythonpath=["."]`, ruff `line-length=100` |
| `backend/app/__init__.py` | Порожній пакет `app` |
| `backend/tests/unit/test_smoke.py` | Smoke-тест |
| `backend/fixtures/.gitkeep`, `backend/scripts/.gitkeep`, `frontend/.gitkeep` | Заглушки каталогів |
| `Makefile` | Цілі `up`, `down`, `logs`, `test`, `lint`, `seed`, `rematch`, `eval-matching`, `scrape-atb` |
| `README.md` | Базовий опис, стек, структура, квікстарт |
| `.env.example` | 14 змінних конфігурації (див. §3) |
| `.gitignore` | Python + Node + `.env` |
| `.github/workflows/ci.yml` | Job `backend`: `ruff check`, `ruff format --check`, `pytest`, `working-directory: backend` |
| `docker-compose.yml` | Сервіс `mongo` (`mongo:8.0`, volume, healthcheck, порт лише `127.0.0.1:27017`) |
| `backend/.venv/` (локально, не комітиться) | Python-оточення для `pip install -e ".[dev]"` |

**Задачі**

- [ ] **0.1** Інструменти: Docker Desktop, Python 3.13, Node.js >=22 LTS, Git.
- [ ] **0.2** Каркас репозиторію: `backend/pyproject.toml`, `backend/app/__init__.py`, `tests/unit/test_smoke.py`, `Makefile`, `README.md`, `.env.example`, `.gitignore`, CI job `backend`, `docker-compose.yml` (`mongo:8.0`), git `main`.
- [ ] **0.3** Python-оточення: `backend/.venv`, `pip install -e ".[dev]"`, `pytest` (smoke-тест), `ruff` / `ruff format`.
- [ ] **0.4** GitHub: remote `price-radar-core`, `git push -u origin main`, захист гілки `main`.
- [ ] **0.5** Локально: `.env` з `.env.example`; `docker compose up -d` → Mongo healthy; перевірка `mongosh`.

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні.

---

### 7.4. Етап 1 — Каркас бекенду + скрапер АТБ

**Фаза 1 · Статус: ⬜ · Власник: І · Залежить від: Етап 0**

**Мета:** отримати сирий JSON із товарами Моршинської з сайту АТБ у `data/raw/atb/{YYYY-MM-DD}/{run_id}.json`.

**Гейт:** `python -m scripts.scrape_atb` (з `backend/`) створює файл у `data/raw/atb/...` із ≥5 товарами Моршинської.

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/core/config.py` | `Settings` на 14 полів `.env.example`; читання `.env` з кореня репо; `RAW_DIR` від кореня |
| `backend/app/scrapers/http_client.py` | `HttpClient`: `aiohttp`, rate limit ≤1 запит/2 с, ≤2 паралельних, `User-Agent`, backoff на 403/429/5xx через `tenacity` |
| `backend/app/scrapers/robots.py` | `can_fetch(url, user_agent)`; перевірка `robots.txt` перед стартом скрапера |
| `backend/app/scrapers/base.py` | Pydantic `RawItem` (`external_id`, `name_raw`, `url`, `image_url`, `regular_price_kop`, `discount_price_kop`, `event_price_kop`, `is_promo`, `in_stock`, `extra`) і абстрактний `BaseScraper` з `fetch_catalog(category_external_id)` |
| `backend/app/scrapers/atb.py` | `ATBScraper`: `aiohttp` + BeautifulSoup, парсинг карток, ціни в копійки, фільтр за брендом «Моршинська» |
| `backend/scripts/scrape_atb.py` | CLI `python -m scripts.scrape_atb`; збереження сирого JSON у `data/raw/atb/{YYYY-MM-DD}/{run_id}.json`; вивід кількості товарів |
| `backend/fixtures/atb/` | 1–2 збережені HTML-сторінки категорії для contract-тестів |
| `Makefile` | Додати ціль `scrape-atb` |

**Задачі**

- [ ] **1.1** Конфігурація: `Settings` (14 полів `.env.example`), читання `.env` з кореня репо, `RAW_DIR` від кореня — `backend/app/core/config.py`.
- [ ] **1.2** HTTP-клієнт + `robots.txt`: ≤1 запит/2 с, UA, backoff 403/429/5xx, `can_fetch()` — `backend/app/scrapers/http_client.py`, `backend/app/scrapers/robots.py`.
- [ ] **1.3** Контракт скрапера: `RawItem`, `BaseScraper` — `backend/app/scrapers/base.py`.
- [ ] **1.4** Скрапер АТБ + CLI: дослідження, фікстури, ціни в копійки, фільтр «Моршинська», сирий JSON — `backend/app/scrapers/atb.py`, `backend/scripts/scrape_atb.py`, `backend/fixtures/atb/`.

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні.

### 7.5. Етап 2 — Нормалізація + MongoDB

**Фаза 1 · Статус: ⬜ · Власник: Є · Залежить від: Етап 1**

**Мета:** сирі товари перетворюються в нормалізовані `store_items`; снапшоти пишуться ідемпотентно.

**Гейт:** після прогону в `store_items` є нормалізовані Моршинські з `pack_size=1.5`, `pack_unit="l"`, `variant="still"`; повторний запуск із тим самим `--run-id` не створює дублів у `price_snapshots`.

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/core/db.py` | Async `AsyncMongoClient`, `get_db()`, `init_indexes()` для всіх колекцій (індекси з §4) |
| `backend/scripts/init_db.py` | Заповнити `stores` (`atb`, `silpo`), `categories` (`drinking_water` + `store_category_map`), створити індекси |
| `backend/app/domain/normalization.py` | `normalize_name`, `parse_pack`, `parse_variant`, `parse_brand`, `compute_unit_price` |
| `backend/app/domain/pricing.py` | `resolve_price`, визначення `price_kind` (`regular`/`discount`/`event`) та `current_price_kop` |
| `backend/app/services/writer.py` | `upsert_store_item`, `normalize_from_name_raw`, `write_snapshot`; унікальність і `price_kind` |
| `backend/tests/unit/test_normalization.py` | Unit-тести на 10+ реальних назв (обсяги, варіанти, бренди, одиниці) |
| `backend/scripts/scrape_atb.py` | Оновити: додати опційний прапор `--run-id` (інакше генерується новий), створювати `scrape_run`, викликати writer, обчислити `unit_price_kop`/`price_kind`, записати снапшот, вивести `found`/`new`/`snapshots_written` |

**Задачі**

- [ ] **2.1** Підключення до MongoDB (`backend/app/core/db.py`, `backend/scripts/init_db.py`, індекси та довідники `stores`/`categories`).
- [ ] **2.2** Нормалізація й ціни (`backend/app/domain/normalization.py`, `pricing.py`, unit-тести `tests/unit/test_normalization.py`).
- [ ] **2.3** Запис у БД (`backend/app/services/writer.py`) та оновлення `backend/scripts/scrape_atb.py` (`--run-id`, створення `scrape_run`, снапшоти).

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

---

### 7.6. Етап 3 — Скрапер Сільпо + метчинг

**Фаза 1 · Статус: ⬜ · Власник: І (3.1–3.2), Є (3.3) · Залежить від: Етап 1 (Сільпо), Етап 2**

**Мета:** товари з двох мереж зіставляються в `products`; з'являється `offers_count = 2`, `auto` і `review`.

**Гейт:** після прогону обох скраперів і метчера в `products` є ≥10 товарів Моршинської з `offers_count = 2`; у `product_matches` є `auto` і `review`. Якщо Сільпо не вдалося на Етапі 3 — fallback: демо на ATB + seed Сільпо (2 мережі закриваються на seed/пізніше).

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/scrapers/silpo.py` | `SilpoScraper`: API-клієнт, якщо є; інакше Playwright (headless), парсинг JSON/HTML → `RawItem`, ціни в копійки, визначення `is_promo` |
| `backend/scripts/scrape_silpo.py` | CLI за аналогією з `scrape_atb.py` |
| `backend/fixtures/silpo/` | HTML/JSON-фікстури Сільпо |
| `backend/app/domain/matching.py` | `hard_match`, `residual_name`, `score_pair`, `classify`; пороги 0.95/0.80, fallback ніколи не `auto` |
| `backend/app/domain/canonical_name.py` | Формування `canonical_name` (`{бренд} {лінійка} {варіант} {обсяг}`) і `search_ngrams` |
| `backend/app/services/matcher.py` | `run_matching`: пошук кандидатів, запис `product_matches`, `create_product`, виклик `recompute_product_stats` |
| `backend/app/services/stats.py` | `recompute_product_stats(product_id)`: `offers_count` і `best_offer` |
| `backend/tests/unit/test_matching.py` | Unit-тести на 10 прикладах: позитивні, негативні, `mismatch`, fallback, пороги |

**Задачі**

- [ ] **3.1** Дослідження каталогу Сільпо (API або Playwright) + збереження фікстур у `backend/fixtures/silpo/`.
- [ ] **3.2** Реалізація `backend/app/scrapers/silpo.py` і CLI `backend/scripts/scrape_silpo.py`.
- [ ] **3.3** Метчинг і статистика (`backend/app/domain/matching.py`, `canonical_name.py`, `services/matcher.py`, `services/stats.py`, тести `tests/unit/test_matching.py`).

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

---

### 7.7. Етап 4 — Публічний API + перший фронтенд

**Фаза 2 · Статус: ⬜ · Власник: Д-я (4.1–4.2), Д-о (4.3) · Залежить від: Етапи 2, 3**

**Мета:** користувач у браузері шукає «Моршинську», бачить ціни ATB/Сільпо, ціну за літр і графік.

**Гейт:** у браузері `http://localhost:5173` працює пошук «Моршинська», відкривається картка, видно ціни двох мереж, ціну за літр, графік (S1+S2).

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/main.py` | `FastAPI(title="PriceRadarUA")`, middleware `request_id`, CORS із `CORS_ORIGINS`, підключення роутерів `/api/v1` |
| `backend/app/api/errors.py` | `ApiError` + handlers для `ApiError`, `RequestValidationError` (422 → `VALIDATION_FAILED` + `details`), `HTTPException`, 429 + `Retry-After` |
| `backend/app/api/deps.py` | Спільні залежності API (сесія Mongo, базові параметри) |
| `backend/app/api/v1/health.py` | `GET /health`, `GET /meta/last-run` |
| `backend/app/api/v1/products.py` | `GET /products` (пошук, фільтри, сортування, пагінація), `GET /products/{id}`; `q` через `search_ngrams` |
| `backend/app/api/v1/offers.py` | `GET /products/{id}/offers` |
| `backend/app/api/v1/history.py` | `GET /products/{id}/history?from=&to=` (бізнес-дати, ≤30 днів, фільтр за `product_id`) |
| `backend/app/api/v1/dictionaries.py` | `GET /categories`, `GET /stores` |
| `backend/app/models/` | Pydantic-схеми відповідей/запитів API |
| `frontend/` | Vite + React + TS: `package.json`, `vite.config.ts` (проксі `/api` → `http://localhost:8000`), `src/main.tsx`, `src/api/client.ts` (zod), `src/pages/CatalogPage.tsx`, `src/pages/ProductPage.tsx`, компоненти/хуки |
| `.github/workflows/ci.yml` | Додати job `frontend`: `eslint`, `tsc --noEmit`, `vitest run` (з Етапу 4) |

**Задачі**

- [ ] **4.1** Каркас FastAPI (`backend/app/main.py`, `api/deps.py`, `api/errors.py`, `api/v1/health.py`, `models/`).
- [ ] **4.2** Публічні роутери (`products.py`, `offers.py`, `history.py`, `dictionaries.py`).
- [ ] **4.3** Фронтенд Vite + React + TS (`client.ts` + Zod, `CatalogPage.tsx`, `ProductPage.tsx`, компоненти/хуки) + job `frontend` у CI.

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

### 7.8. Етап 5 — Вся категорія + rematch + CLI + golden

**Фаза 2 · Статус: ⬜ · Власник: Є (5.2, 5.4), І (5.1, 5.3) · Залежить від: Етапи 3, 4**

**Мета:** ≥100 товарів у `products`; є CLI для ручного запуску й `rematch` без HTTP; зібрано golden dataset і `eval-matching`.

**Гейт:** `cd backend && python -m scripts.run_pipeline --store all --type scrape` + `make rematch` дає ≥100 `products`, ≥30 з `offers_count >= 2`; `make eval-matching` дає precision ≥0.90 на golden dataset (100+100 пар, ціль 300).

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/scrapers/atb.py`, `backend/app/scrapers/silpo.py` | Зняти фільтр `brand == "Моршинська"`; збирати всю категорію «Питна вода» (0.5/1/1.5/2 л) |
| `backend/scripts/rematch.py` | Повторний метчинг без HTTP за правилами §4 (`rejected`/`approved`/`auto` пропускати; `review` перерахувати; кілька `review` дозволені; `recompute_product_stats`; снапшоти не змінювати) |
| `Makefile` | Додати цілі `rematch` і `eval-matching` |
| `backend/scripts/run_pipeline.py` | CLI: `--store atb\|silpo\|all`, `--type scrape\|recompute`; запуск з `backend/`: `python -m scripts.run_pipeline --store all --type scrape`; пише `scrape_runs`; для `recompute` — без HTTP і без зміни `price_snapshots` |
| `backend/fixtures/golden/` | JSONL-пари `(store_item, candidate_store_item, label)`: 100 позитивних + 100 негативних на старті, ціль 300; складні негативи |
| `backend/scripts/eval_matching.py` | Прогін `score_pair`/`classify` на golden-парах; precision, recall, розподіл по зонах; критерій precision ≥0.90 на auto-зоні |

**Задачі**

- [ ] **5.1** Зняти фільтр «Моршинська» у `atb.py` та `silpo.py`, зібрати всю категорію «Питна вода».
- [ ] **5.2** Повторний метчинг без HTTP (`backend/scripts/rematch.py` + ціль `rematch` у `Makefile`).
- [ ] **5.3** Єдиний CLI запуску (`backend/scripts/run_pipeline.py` з `--store` і `--type`).
- [ ] **5.4** Golden dataset (100+100 пар у `backend/fixtures/golden/`) + `backend/scripts/eval_matching.py` + `make eval-matching`.

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

---

### 7.9. Етап 6 — Адмінка: auth + API + UI

**Фаза 3 · Статус: ⬜ · Власник: Д-я (6.1–6.2), Д-о (6.3) · Залежить від: Етапи 4, 5**

**Мета:** адмін логіниться, бачить чергу рев'ю, підтверджує/відхиляє пари, запускає ручний збір і бачить історію за весь час.

**Гейт:** адмін логіниться, підтверджує пару з сірої зони (`reviewed_by`, інші `review`-пари того ж `store_item_id` → `rejected`, пара більше не пропонується), `POST /admin/runs` з авторизацією створює `pending`-задачу (виконує worker з Етапу 7), без cookie → 401.

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/core/security.py` | `hash_password`/`verify_password` (Argon2id), `create_session`, `get_current_admin`, cookie (`session_id` HttpOnly, `csrf_token` не HttpOnly), CSRF для logout та небезпечних методів |
| `backend/app/core/rate_limit.py` | Rate limit логіну 5 спроб/хв на IP + lockout 5 невдач → 15 хв |
| `backend/app/api/v1/admin/auth.py` | `POST /admin/auth/login`, `POST /admin/auth/logout` |
| `backend/scripts/create_admin.py` | Створити першого адміна з `ADMIN_EMAIL`/`ADMIN_PASSWORD` |
| `backend/app/api/v1/admin/runs.py` | `GET /admin/runs`, `POST /admin/runs` (завжди auth; `pending`-задачі; `task_id`), `GET /admin/runs/{id}` |
| `backend/app/api/v1/admin/matches.py` | `GET /admin/matches?status=review`, `POST .../approve`, `POST .../reject` (з `recompute_product_stats` і переведенням інших `review` у `rejected`) |
| `backend/app/api/v1/admin/store_items.py` | `PATCH /admin/store-items/{id}` → `rematch` + `recompute_product_stats` |
| `backend/app/api/v1/admin/catalog.py` | `PATCH /admin/stores/{id}`, `PATCH /admin/categories/{id}`, `GET /admin/products/{id}/history` (за весь час) |
| `backend/app/api/v1/admin/alerts.py` | `GET /admin/alerts` |
| `frontend/src/api/client.ts` | Адмінські запити з cookie та `X-CSRF-Token` |
| `frontend/src/pages/AdminLoginPage.tsx` | Форма email/пароль → `/admin/auth/login`; збереження CSRF-токена |
| `frontend/src/pages/AdminMatchesPage.tsx` | Таблиця пар: назви ATB/Сільпо, score, Approve/Reject; рядок зникає після дії |
| `frontend/src/pages/AdminRunsPage.tsx` | Таблиця прогонів (дата, статус, `items_found`), форма ручного запуску (магазин, тип) |

**Задачі**

- [ ] **6.1** Авторизація (`core/security.py`, `core/rate_limit.py`, `api/v1/admin/auth.py`, `scripts/create_admin.py`).
- [ ] **6.2** Адмін-API (`runs.py`, `matches.py`, `store_items.py`, `catalog.py`, `alerts.py`).
- [ ] **6.3** Адмін-UI (`client.ts` з `X-CSRF-Token`, `AdminLoginPage.tsx`, `AdminMatchesPage.tsx`, `AdminRunsPage.tsx`).

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

---

### 7.10. Етап 7 — Черга + worker + scheduler

**Фаза 3 · Статус: ⬜ · Власник: І · Залежить від: Етапи 3, 4, 6.2.1**

**Мета:** нічний прогін стартує сам о 01:00; ручний обганяє нічний; retry працює.

**Гейт:** `docker compose up` піднімає `api`, `worker` і `scheduler`; ручний запуск через адмінку створює `pending`-задачу, worker її виконує (1 задача = 1 `scrape_run` з одним `store_id`; статуси `running`/`success`/`partial`/`failed`); нічний запуск (можна перевірити зміною часу) створює задачі сам; retry використовує той самий `run_id`.

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/services/queue.py` | `enqueue_task`, `claim_task` (`find_one_and_update`, `status="pending"`, `$or` на `next_attempt_at`), `finish_task`, `retry_or_fail` (3 спроби, backoff, `failed` + алерт, `run_id` перевикористовується) |
| `backend/app/worker.py` | Нескінченний цикл: `claim_task()` → `runner.run(task)`; `sleep(5)` якщо `None`; логування з `run_id` |
| `backend/app/services/runner.py` | Оркестрація: scraper → raw save → normalize → matcher → snapshots (`product_id` nullable) → `recompute_product_stats` → update `scrape_run` |
| `backend/app/scheduler.py` | APScheduler: `CronTrigger(hour=1, minute=0, timezone="Europe/Kyiv")` створює `scrape_tasks` для enabled магазинів (`priority=2`); окрема джоба о 06:00 перевіряє незавершені нічні задачі → `run_overdue` |
| `backend/app/core/logging.py` | Структуровані логи (`loguru`) з `run_id`/`request_id` |
| `backend/Dockerfile` | Образ бекенду (FastAPI) для `api`, `worker`, `scheduler` (з'являється на Етапі 7) |
| `docker-compose.yml` | Додати сервіси `api`, `worker` і `scheduler` (з `backend/Dockerfile`); `mongo` уже є |

**Задачі**

- [ ] **7.1** Черга завдань і структуроване логування (`services/queue.py`, `core/logging.py`).
- [ ] **7.2** Оркестратор і воркер (`services/runner.py`, `worker.py`).
- [ ] **7.3** Планувальник (`scheduler.py`: нічний запуск 01:00 Europe/Kyiv + перевірка `run_overdue` о 06:00).
- [ ] **7.4** Контейнеризація (`backend/Dockerfile`, додати `api`, `worker`, `scheduler` у `docker-compose.yml`).

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

### 7.11. Етап 8 — Тести, фікстури, CI

**Фаза 4 · Статус: ⬜ · Власник: власник модуля + І · Залежить від: Етапи 4–7**

**Мета:** PR не мержиться, якщо щось зламано; критичні модулі покриті тестами, CI зелений.

**Гейт:** CI зелений на `main`; PR блокується при помилці; є тести на критичні модулі (нормалізація, ціни, метчинг, черга, auth, ідемпотентність); coverage-гейт ≥70% — backlog, не критерій (`pytest-cov` не обов'язковий).

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/tests/unit/test_normalization.py`, `test_matching.py` | Розширити наявні unit-тести (10+ кейсів, пороги, fallback) |
| `backend/tests/unit/test_pricing.py` | `price_kind`, `unit_price`, `resolve_price` |
| `backend/tests/unit/test_canonical_name.py` | Канонічна назва та `search_ngrams` |
| `backend/tests/contract/test_atb_parser.py` | Парсинг збереженого HTML з `backend/fixtures/atb/`, перевірка кількості й полів |
| `backend/tests/contract/test_silpo_parser.py` | Парсинг фікстур з `backend/fixtures/silpo/` |
| `backend/tests/integration/test_idempotency.py` | Двічі прогнати writer на тих самих `RawItem` з тим самим `run_id`; кількість `store_items`/`price_snapshots` не змінилася; тестова Mongo — service container / окрема БД |
| `backend/tests/integration/test_queue.py` | Два паралельних `claim_task` → лише один отримує; retry: `attempts` росте, після 3 → `failed`; `run_id` перевикористовується |
| `backend/tests/api/test_products.py` | Пагінація, фільтри, 404, 422, порожня сторінка, невалідний `ObjectId` → 404 |
| `backend/tests/api/test_auth.py` | Публічні без cookie 200; адмінські без cookie 401 (403 за потреби); з cookie 200; CSRF; 429 + `Retry-After` |
| `frontend/src/**/*.test.tsx` | Vitest + Testing Library: каталог/порожній стан/пагінація, картка (три стани цін, графік <2 точок), адмін (форма логіну, approve/reject) |
| `frontend/Dockerfile`, `docker-compose.yml` | `frontend/Dockerfile`: multi-stage збірка React → Nginx; `docker-compose.yml`: сервіси `web` (React build → Nginx) і `nginx` (reverse proxy); `docker compose build` у CI |
| `.github/workflows/ci.yml` | Оновити: job `backend` (є з Етапу 0), `frontend` (з Етапу 4), `docker` (`docker compose build`) — на Етапі 8; service container `mongo`; `make eval-matching` — неблокуче, але видиме (артефакт/лог) |
| `backend/fixtures/atb/`, `backend/fixtures/silpo/` | Переконатися, що фікстури закомічені й актуальні |
| `nginx/default.conf` | Конфіг reverse proxy: проксування `/api` на `api:8000`, статика фронтенду з `try_files` для SPA-роутингу |

**Задачі**

- [ ] **8.1** Розширити unit-тести (`test_normalization.py`, `test_matching.py`, `test_pricing.py`, `test_canonical_name.py`) + contract-тести парсерів (`test_atb_parser.py`, `test_silpo_parser.py`).
- [ ] **8.2** Integration- та API-тести (`test_idempotency.py`, `test_queue.py`, `test_products.py`, `test_auth.py`).
- [ ] **8.3** Frontend-тести на Vitest + Testing Library (`frontend/src/**/*.test.tsx`).
- [ ] **8.4** Інфраструктура й CI (`nginx/default.conf`, `frontend/Dockerfile`, сервіси `web`/`nginx` у `docker-compose.yml`, job `docker` та service container `mongo` у `ci.yml`).

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

---

### 7.12. Етап 9 — Алерти, бекапи, health

**Фаза 4 · Статус: ⬜ · Власник: І (9.1–9.2), Д-я (9.3) · Залежить від: Етапи 6, 7**

**Мета:** система сама повідомляє про збої; бекап відновлюється на чистій машині; `/health` показує свіжі прогони.

**Гейт:** штучний збій (наприклад, вимкнути мережу) → подія в колекції `alerts` і лог із `run_id`; бекап відновлено на чистій машині; `/health` показує свіжі прогони.

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/app/services/alerts.py` | Обов'язковий запис у `alerts`, тригери: `run_failed`, `store_blocked`, `sku_anomaly`, `run_overdue`, `empty_result`, `matching_anomaly` |
| `backend/app/worker.py` | Викликати алерти у відповідних місцях (падіння, порожній результат, аномалії) |
| `backend/app/scheduler.py` | Викликати `run_overdue` о 06:00; запуск бекапу перед нічним прогоном (00:50) |
| `backend/app/services/backup.py`, `backend/scripts/backup.py` | `mongodump` у `backups/{YYYY-MM-DD}/db/`; копіювати `data/raw/` і `.env.example`; retention 7 днів |
| `backend/app/api/v1/admin/alerts.py` | `GET /admin/alerts` (якщо ще не реалізовано на Етапі 6) |
| `frontend/src/pages/AdminAlertsPage.tsx` | Сторінка алертів в адмінці |
| `backend/app/api/v1/health.py` | Розширити `GET /api/v1/health`: перевірка підключення до Mongo + останній прогін по кожній мережі |
| `docs/RUNBOOK.md` | Задокументувати відновлення з бекапу на чистій машині |

**Задачі**

- [ ] **9.1** Внутрішні алерти (`services/alerts.py` із обов'язковим записом у `alerts`, інтеграція в `worker.py`/`scheduler.py`, `AdminAlertsPage.tsx`).
- [ ] **9.2** Бекапи (`services/backup.py`, `scripts/backup.py`, запуск у `scheduler.py` о 00:50, перевірка відновлення на чистій машині).
- [ ] **9.3** Розширення `GET /api/v1/health` + документація відновлення в `docs/RUNBOOK.md`.

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

---

### 7.13. Етап 10 — Seed, документація, демо

**Фаза 4 · Статус: ⬜ · Власник: усі · Залежить від: Етапи 1–9**

**Мета:** демо відтворюється з нуля за 15 хв без живих парсерів; документація й DoD закриті.

**Гейт:** усі пункти Definition of Done (§9); демо з нуля ≤15 хв; сценарії S1–S4; `docker compose up` на чистій машині → `make seed` → робочий додаток.

**Файли етапу**

| Файл | Що робимо |
|---|---|
| `backend/scripts/seed.py` | Завантажити фікстури з `backend/fixtures/` (ATB, Сільпо); normalize → match → snapshots на 7 днів (згенерувати дати); створити тестового адміна з `ADMIN_EMAIL`/`ADMIN_PASSWORD`; вивести `products`/`matches`/`snapshots` |
| `Makefile` | Додати ціль `seed` |
| `README.md` | Квікстарт: `git clone`, `.env`, `docker compose up`, `make seed`, URL; посилання на `docs/ARCHITECTURE.md` і `/docs` |
| `docs/ARCHITECTURE.md` | Схема компонентів, потік даних одного прогону, короткі ADR (Mongo, черга в Mongo, Playwright fallback, серверні сесії) |
| `docs/ADR/` | ADR-документи (за планом) |
| `docs/RUNBOOK.md` | Розгортання на VPS, відновлення з бекапу, ручний запуск, де шукати логи (`run_id`/`request_id`), дії при 403/429 |

**Задачі**

- [ ] **10.1** Демо-дані (`backend/scripts/seed.py` із генерацією 7 днів історії + тестового адміна, ціль `seed` у `Makefile`).
- [ ] **10.2** Документація (оновлення `README.md`, `docs/ARCHITECTURE.md`, `docs/ADR/`, `docs/RUNBOOK.md`, перевірка Swagger `/docs`).
- [ ] **10.3** Фінальне демо: сценарії S1–S4 і перевірка розгортання з нуля на чистій машині за ≤15 хв.

**Мінізадачі / мікрозадачі**

🔸 Мінізадачі / мікрозадачі — на узгодженні (наступні кола).

---

## 8. Порядок виконання

1. **Етап 0** (усі / І) — репо, Mongo, `.env`, CI `backend`.
2. **Етап 1** (І) — `config.py`, `HttpClient`, `robots.txt`, `BaseScraper`, `ATBScraper` (Моршинська).
3. **Етап 2** (Є) — `db.py`, `init_db.py`, нормалізація, `pricing.py`, `writer.py`, `--run-id` + `scrape_run` у `scrape_atb.py`.
4. **Етап 3** (І + Є паралельно) — **І:** `SilpoScraper` (API або Playwright); **Є:** `matching.py`, `canonical_name.py`, `matcher.py`, `stats.py`.
5. **Етап 4** (Д-я + Д-о паралельно) — **Д-я:** публічний FastAPI; **Д-о:** Vite + React (каталог, картка, графік, CI `frontend`).
6. **Етап 5** (І + Є паралельно) — **І:** зняття фільтра бренду, `run_pipeline.py`; **Є:** `rematch.py`, golden dataset, `eval_matching.py`.
7. **Етап 6** (Д-я + Д-о) — **Д-я:** auth, сесії, CSRF, адмін-API; **Д-о:** сторінки логіну, рев'ю, прогонів.
8. **Етап 7** (І) — черга, `worker.py`, `runner.py`, `scheduler.py`, `backend/Dockerfile`, оновлення `docker-compose.yml`.
9. **Етап 8** (усі + І) — unit/contract/integration/API/frontend-тести, `nginx/default.conf`, `frontend/Dockerfile`, `docker compose build` у CI.
10. **Етап 9** (І + Д-я) — **І:** `alerts.py` (колекція `alerts`), бекапи; **Д-я:** `/health`, `AdminAlertsPage`.
11. **Етап 10** (усі) — `seed.py`, README, `ARCHITECTURE.md`, `RUNBOOK.md`, демо S1–S4.

---

## 9. Definition of Done

- ≥100 товарів у `products`.
- Історія ≥7 днів у `price_snapshots`: seed генерує 7 днів для демо; додатково щоденні реальні прогони з Етапів 3–4 (ціль — 3 нічні прогони поспіль без людини; для реальних днів — «скільки встигнемо»).
- Golden dataset зібрано (100+100 пар на старті, ціль 300; «схожі, але різні» негативи), і `make eval-matching` дає precision ≥0.90 на auto-зоні.
- Користувач проходить S1 + S2 без допомоги.
- Адмін: логін, ручний запуск, історія за весь час, approve/reject пари (з `reviewed_by`/`reviewed_at`, без повторної пропозиції).
- `docker compose up` на чистій машині → робочий додаток.
- `make seed` → демо без живих парсерів.
- CI зелений; блокуючі перевірки на місці (job `backend` з Етапу 0, `frontend` — з Етапу 4, `docker compose build` — на Етапі 8).
- Тести на критичні модулі (нормалізація, ціни, метчинг, черга, auth, ідемпотентність) — обов'язково. Покриття ≥70% — **не критерій** (backlog); `pytest-cov` не обов'язковий.
- README + ARCHITECTURE + OpenAPI + RUNBOOK + звіт + презентація.

---

## 10. Ризики й план реагування

### Продуктові / планові ризики

1. **Сільпо складніший за ATB** — ціль — Етап 3; не затягувати понад тайм-бокс Етапу 3; якщо API/Playwright не дається — fallback: демо на ATB + seed Сільпо.
2. **Метчинг «на око»** — пороги 0.95/0.80 зафіксовані, але обов'язково перевірити на golden dataset (100+100 пар на старті, ціль 300; це не «відкласти», а обов'язково); якщо precision <0.9 — підняти auto до 0.97.
3. **Ідемпотентність** — унікальні індекси `(run_id, store_item_id)` і `(store_id, external_id)`; тест «двічі прогнати — кількість не змінилась» обов'язковий; `run_id` перевикористовується при retry.
4. **Час на адмінку** — легко «розповзається»; мінімум: логін + черга рев'ю + ручний запуск + історія.
5. **Docker на машинах команди** — перевірити `docker compose up` на чистій машині ще на Етапі 1, а не в кінці.
6. **Обсяг щільний** — якщо Етапи 6–7 відстають, різати третю хвилю, а не ядро.
7. **Історія 7 днів** — реальні прогони починаються з Етапів 3–4; якщо ночей не вистачить, для демо seed генерує 7 днів (але без реальних прогонів DoD не вважається повністю закритим; ціль — 3 нічні прогони поспіль, «скільки встигнемо»).
8. **Тести без coverage-гейту** — не гнатися за ≥70%; обов'язкові тести на критичні модулі (нормалізація, ціни, метчинг, черга, auth, ідемпотентність), coverage — backlog.

### Технічні ризики

- **403/429:** дотримуватися `robots.txt`, лімітів (≤1 запит/2 с на домен, ≤2 паралельних HTTP), backoff; на 403/429 — стоп по магазину на ніч + алерт; проксі — лише опційно, не для обходу лімітів; без агресивних ретраїв.
- **Зміна верстки сайтів:** contract-тести на збережених фікстурах у репо, а не на живих сайтах; періодично оновлювати фікстури; ручний smoke перед релізом.
- **`RAW_DIR` від кореня репо:** шляхи рахувати від кореня (`RAW_DIR=data/raw`), не від `backend/`; перевірити запуск скриптів з різних cwd; `data/raw/{store_slug}/{YYYY-MM-DD}/{run_id}.json`.
- **Історія з `product_id` лише з Етапу 3 (backfill немає):** снапшоти до метчингу / незматчені мають `product_id = null` і не входять в історію товару; окремого backfill у MVP немає; демо-історію дає seed (7 днів).
- **`frontend/.gitkeep` перед Vite:** `npm create vite@latest frontend` може відмовитися/запитати через непорожній каталог; прибрати `.gitkeep` перед створенням або створити Vite у тимчасовому каталозі й перенести.
- **`make` на Windows:** GNU Make може бути відсутній; використовувати WSL/Git Bash або виконувати команди з Makefile вручну; зафіксувати в README.
- **`playwright install chromium` лише якщо Сільпо не через API:** якщо обрано API — браузер не ставити; якщо Playwright — закласти час/місце на встановлення Chromium і перевірити memory limits.
- **1 worker, ≤2 HTTP:** не збільшувати кількість воркерів і паралельних HTTP; 1 активна задача за раз; інакше — ризик 403/429 і ускладнення черги.
- **`.env` не комітити:** перевірити `.gitignore`; у бекапах — лише `.env.example`; не логувати секрети; після відновлення перевірити, що `.env` створено локально з `.env.example`.

---

## 11. Що ріжемо

| Пріоритет | Що | Якщо немає часу |
|---|---|---|
| Ядро | ATB → нормалізація → БД | не ріжемо |
| Ядро | метчинг + порівняння | не ріжемо |
| Ядро | публічний фронт (пошук, картка, ціна/л) | не ріжемо |
| Ядро | ручний запуск (хоч CLI) | не ріжемо |
| Обов'язково | golden dataset + `make eval-matching` | не ріжемо (Етап 5, precision ≥0.90) |
| Друга хвиля | Сільпо | ціль — Етап 3; якщо API/Playwright не дається в тайм-бокс — fallback: демо на ATB + seed Сільпо |
| Друга хвиля | адмінка | мінімум: черга рев'ю + ручний запуск |
| Друга хвиля | історія + графік | мінімум: 7 днів (seed генерує 7 днів для демо; реальні прогони з Етапів 3–4, скільком встигнемо) |
| Друга хвиля | черга в Mongo | мінімум: синхронний запуск + `priority` |
| Друга хвиля | CI | мінімум: `ruff` + `pytest` (Етап 0, лише job `backend`); `frontend` — з Етапу 4; `docker compose build` — на Етапі 8 |
| Третя хвиля | бекапи | відкласти (але runbook описати) |
| Третя хвиля | VPS/домен | демо локально |
| Третя хвиля | повна документація | мінімум: README + ARCHITECTURE |

> Покриття ≥70% — **не критерій** і не в таблиці різання: замість нього обов'язкові тести на критичні модулі (нормалізація, ціни, метчинг, черга, auth, ідемпотентність); coverage-гейт — backlog.

---

## 12. Журнал рішень

1. **Структура репо.** Див. §3 (єдине джерело правди щодо дерева репозиторію; етапи появи файлів — там же).
2. **DoD / план.** ≥100 товарів; історія ≥7 днів (seed 7 днів для демо + реальні щоденні прогони з Етапів 3–4; ціль — 3 нічні прогони поспіль, «скільки встигнемо»); golden dataset 100+100 (ціль 300) обов'язковий, `make eval-matching` precision ≥0.90 (Етап 5); покриття ≥70% — backlog, не критерій (замінено тестами на критичні модулі; `pytest-cov` не обов'язковий); Сільпо — ціль Етап 3, fallback — демо на ATB + seed Сільпо.
3. **Ролі команди.** І — scraping, черга/worker/scheduler, DevOps/CI, бекапи, алерти; Є — схема MongoDB, нормалізація, метчинг, golden dataset; Д-я — публічний API, авторизація, адмін-API; Д-о — React-фронт і адмін-UI; тести — власник модуля.
4. **Задачі/черга/runs.** Задача = `(store_id, category_id)`; повний запуск = N задач (по задачі на мережу); 1 задача = 1 `run_id` = 1 `scrape_run` з одним `store_id`; `recompute` — окремий `type`; `scrape_tasks.run_id` записується при старті й перевикористовується при retry; статуси `scrape_runs`: `running | success | partial | failed`. Ручний запуск на Етапі 5 — через CLI `backend/scripts/run_pipeline.py`; `POST /admin/runs` — з Етапу 6 і завжди з авторизацією (pending-задачі виконує worker з Етапу 7).
5. **`recompute`.** Перерахунок нормалізації `store_items` (з `name_raw`), метчингу, `unit_price`, агрегатів `products.offers_count`/`best_offer` з наявних даних; `price_snapshots` не змінює (append-only); нові снапшоти — лише через `scrape`.
6. **Снапшоти.** Append-only; `unique(run_id, store_item_id)`; `product_id` nullable (null, поки товар не зматчено); індекси `(product_id, date)`, `(store_id, date)`; денний канонічний = останній `captured_at` за дату; retry з тим самим `run_id` дублів не створює.
7. **`product_matches` (пара кандидатів).** Поля: `store_item_id`, `candidate_store_item_id`, `product_id` (nullable), `score`, `method` (`hard|fallback`), `fallback` (bool), `matched_fields` (list), `status` (`auto|review|approved|rejected`), `reviewed_by`, `reviewed_at`, `created_at`, `updated_at`; індекси `unique(store_item_id, candidate_store_item_id)`, `(status, score)`, `(product_id, status)`, `(store_item_id, status)`. Approve: створити/знайти `product`, `product_id`, `status=approved`, `reviewed_by/at`; інші `review`-пари того ж `store_item_id` → `rejected`. Rematch: обробляє `store_items`, що не мають жодного `auto`/`approved`; пари `rejected`/`approved`/`auto` пропускає; наявні `review` перераховує/оновлює; кілька `review`-кандидатів дозволені.
8. **Метчинг.** `hard_match` → `match | mismatch | missing`; `mismatch` → reject (скор 0.0); `missing` → fallback fuzzy по `name_norm`, ніколи не auto; `classify(score, fallback)`: fallback → ≥0.80 `review`, <0.80 `reject`; не fallback → ≥0.95 `auto`, 0.80–0.95 `review`, <0.80 `reject`. Кандидати: активні `store_items` інших мереж тієї ж категорії; hard — індекс `(brand, pack_size, variant)`; fallback — fuzzy з top-N.
9. **Одиниці.** `pack_unit` нормалізовано лише `l | kg` (`ml`→`l`, `g`→`kg`); `compute_unit_price(price_kop, pack_size) -> int` = `round(price_kop / pack_size)` копійок за л/кг.
10. **`store_items`.** Додано `category_id`, `in_stock`, `price_kind`, `regular_price_kop`, `discount_price_kop`, `event_price_kop`, `current_price_kop`, `unit_price_kop`, `updated_at`; правило `is_promo == (price_kind != "regular")`.
11. **Агрегати `products`.** `offers_count`/`best_offer` оновлює єдина `recompute_product_stats(product_id)`; виклики: кінець runner, approve/reject, `PATCH /admin/store-items/{id}`, `rematch`. `offers_count` = кількість активних (`is_active`) `store_items` зі статусом match `auto`/`approved`; `best_offer` = мінімальна актуальна ціна (`current_price_kop`) серед `in_stock` + `store_id`, `price_kind`, `date`; `null`, якщо немає `in_stock`.
12. **Пошук MVP.** `products.search_ngrams` (масив) + multikey-індекс; `q` нормалізується й екранується, сирим у `$regex` не вставляється; «характеристики» на старті не шукаються.
13. **Помилки/API.** Конверт `{code, message, details, request_id}` для всіх помилок, включно з 422 (нормалізований handler), `HTTPException` 404/405, 429 + `Retry-After`. Невалідний `ObjectId` у шляху → 404; невалідні query-параметри → 422. Історія: `from`/`to` — бізнес-дати `YYYY-MM-DD` у `Europe/Kyiv`; публічно ≤30 днів; пропущені дні не заповнюються. Фільтр `category` у публічному `GET /products` не входить у MVP.
14. **Адмінка/безпека.** `admin_sessions`: `unique(session_id)` + TTL(`expires_at`); `admin_users`: `unique(email)`; TTL сесії з `SESSION_TTL_HOURS` (default 12); lockout: 5 невдалих → `locked_until = now + 15 хв`; CSRF не до логіну, застосовується до logout та інших небезпечних методів; cookie `session_id` HttpOnly, `csrf_token` не HttpOnly; `COOKIE_SECURE` з конфіга (dev `false`). `PATCH /admin/store-items/{id}` після зміни запускає `rematch` для item і `recompute_product_stats`.
15. **Конфіг (`.env.example`).** `MONGO_URI`, `MONGO_DB`, `USER_AGENT`, `RATE_LIMIT_SECONDS`, `MAX_CONCURRENCY`, `USE_PROXY`, `PROXY_URL`, `SESSION_TTL_HOURS`, `COOKIE_SECURE`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `RAW_DIR`, `CORS_ORIGINS`, `ENV`. `RAW_DIR=data/raw`; сирі файли `data/raw/{store_slug}/{YYYY-MM-DD}/{run_id}.json`.
16. **CI.** Етап 0 — лише job `backend` (`ruff check`, `ruff format --check`, `pytest`) з `working-directory: backend`; job `frontend` — з Етапу 4; `docker compose build` — на Етапі 8.
17. **Дрібні виправлення.** Фронтенд ставить test/lint-залежності разом з каркасом (`eslint`, `prettier`/конфіг, `vitest`, `@testing-library/react`, `jsdom`); in-memory заглушки Mongo прибрано — лише Mongo service container; `docker-compose.yml` на етапі 0 — лише `mongo`; цілі `Makefile`: `up`, `down`, `logs`, `test`, `lint`, `seed`, `rematch`, `eval-matching`, `scrape-atb`; далі додаються за планом.
18. До Етапу 5 `scrape_run` створюють безпосередньо CLI-скрипти `scrape_atb.py` / `scrape_silpo.py` (підтримують опційний `--run-id` для ідемпотентних перезапусків)
---

## 13. Відкриті питання

### Продуктові та організаційні питання

- **Місце хмарного сховища для бекапів** — цільове рішення «гібрид: локально + хмара», конкретний провайдер не вибрано — ❓ на узгодженні.
- **Ролі команди** — закрито, див. §2.
- **Юридична оцінка ToS** — лишається відкритою — ❓ на узгодженні (юридичних висновків не надаємо).

### Технічні питання (позначено ❓ на узгодженні)

---

## 14. Додатки

### 14.1. `.env.example`

```dotenv
# ─── MongoDB ────────────────────────────────────────────────
MONGO_URI=mongodb://localhost:27017
MONGO_DB=price_radar

# ─── Збір даних (етика скрапінгу) ───────────────────────────
USER_AGENT=PriceRadarUA/0.1 (student project; +https://github.com/PriceRadarUA/price-radar-core)
RATE_LIMIT_SECONDS=2.0
MAX_CONCURRENCY=2
USE_PROXY=false
PROXY_URL=

# ─── Сесії та адмінка ───────────────────────────────────────
SESSION_TTL_HOURS=12
COOKIE_SECURE=false
ADMIN_EMAIL=admin@example.com
# лише для локального create_admin/seed; у проді — порожньо
ADMIN_PASSWORD=

# ─── Шляхи, CORS та режим ───────────────────────────────────
RAW_DIR=data/raw
CORS_ORIGINS=http://localhost:5173
ENV=dev
```

### 14.2. `Makefile`

```makefile
# PriceRadarUA — Makefile (запускати з кореня репозиторію)

.PHONY: up down logs test lint seed rematch eval-matching scrape-atb

# ─── Інфраструктура (MongoDB) ───────────────────────────────
up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

# ─── Якість коду (backend) ──────────────────────────────────
test:
	cd backend && python -m pytest

lint:
	cd backend && ruff check . && ruff format --check .

# ─── Службові скрипти (з'являться після відповідних етапів) ─
seed:
	cd backend && python -m scripts.seed

rematch:
	cd backend && python -m scripts.rematch

eval-matching:
	cd backend && python -m scripts.eval_matching

scrape-atb:
	cd backend && python -m scripts.scrape_atb
```
