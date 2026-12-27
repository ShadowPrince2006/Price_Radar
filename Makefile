# PriceRadarUA — Makefile (запускати з кореня репозиторію)
# Цілі — короткі обгортки над командами з §3 PROJECT_MASTER.md.
# На Windows потрібен WSL/Git Bash або ручне виконання команд (див. README).

# .PHONY: цілі, які не відповідають файлам; make завжди виконує їх,
# навіть якщо поруч є файл з такою ж назвою.
.PHONY: up down logs test lint seed rematch eval-matching scrape-atb

# ─── Інфраструктура (MongoDB) ───────────────────────────────
up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

# ─── Якість коду (backend) ──────────────────────────────────
# cd backend && ... — бо всі команди стосуються backend/ (§3).
test:
	cd backend && python -m pytest

# ruff check — пошук помилок/зауважень; ruff format --check — перевірка формату
# без зміни файлів (щоб CI падав, а не переписував код).
lint:
	cd backend && ruff check . && ruff format --check .

# ─── Службові скрипти ───────────────────────────────────────
# Ці цілі "заготовки": скрипти з'являться на пізніших етапах
# (scrape-atb — Етап 1, rematch/eval-matching — Етап 5, seed — Етап 10).
seed:
	cd backend && python -m scripts.seed

rematch:
	cd backend && python -m scripts.rematch

eval-matching:
	cd backend && python -m scripts.eval_matching

scrape-atb:
	cd backend && python -m scripts.scrape_atb