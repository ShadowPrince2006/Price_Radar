"""CLI скрапера АТБ (Етап 1 + інтеграція з MongoDB на Етапі 2).

Запуск з backend/:
    python -m scripts.scrape_atb
    python -m scripts.scrape_atb --run-id my-custom-id
    python -m scripts.scrape_atb --category mineralna-i-pitna-voda
    python -m scripts.scrape_atb --max-pages 5

Що робить:
  1. Перевіряє robots.txt (can_fetch) — §6.
  2. Створює/оновлює запис scrape_run (status='running') у MongoDB.
  3. Тягне HTML категорії через HttpClient та парсить у RawItem'и.
  4. Зберігає сирий JSON у data/raw/atb/{YYYY-MM-DD}/{run_id}.json.
  5. Нормалізує й записує товари в store_items та ідемпотентно пише price_snapshots.
  6. Оновлює scrape_run (status='success'/'partial'/'failed') і виводить статистику.
"""

import argparse
import asyncio
import json
import sys
import uuid
from datetime import UTC, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from app.core.config import settings
from app.core.db import close_db, get_db, init_indexes
from app.scrapers.atb import ATB_BASE_URL, ATBScraper
from app.scrapers.http_client import HttpClient, RateLimitedError
from app.scrapers.robots import can_fetch
from app.services.writer import upsert_store_item, write_snapshot

# Слаг категорії «Питна вода» на сайті АТБ (з фікстури)
DEFAULT_CATEGORY = "mineralna-i-pitna-voda"
# Запобіжник проти нескінченної пагінації (за замовчуванням)
DEFAULT_MAX_PAGES = 20


def _kyiv_business_date(now: datetime) -> str:
    """Отримати бізнес-дату YYYY-MM-DD у часовому поясі Europe/Kyiv."""
    try:
        tz = ZoneInfo("Europe/Kyiv")
        return now.astimezone(tz).strftime("%Y-%m-%d")
    except ZoneInfoNotFoundError:
        return now.astimezone().strftime("%Y-%m-%d")


async def scrape(category_slug: str, run_id: str, max_pages: int) -> None:
    """Виконати один прогін скрапера, зберегти сирий JSON і записати дані в MongoDB."""
    url = f"{ATB_BASE_URL}/catalog/{category_slug}"

    # 1. robots.txt — §6: перевіряємо ПЕРЕД стартом збору
    print(f"[robots] перевірка {url} ...")
    if not await can_fetch(url):
        print("[robots] ЗАБОРОНЕНО robots.txt — перериваю")
        sys.exit(1)
    print("[robots] OK")

    db = get_db()
    try:
        await init_indexes(db)

        store = await db.stores.find_one({"slug": "atb"})
        category = await db.categories.find_one({"slug": "drinking_water"})
        if store is None or category is None:
            print(
                "[db] Довідники stores/categories не ініціалізовано. "
                "Запусти: python -m scripts.init_db"
            )
            sys.exit(1)

        store_id = store["_id"]
        category_id = category["_id"]
        started_at = datetime.now(UTC)
        business_date = _kyiv_business_date(started_at)

        # 2. Зафіксувати старт scrape_run (upsert за run_id для ідемпотентних перезапусків)
        await db.scrape_runs.update_one(
            {"run_id": run_id},
            {
                "$set": {
                    "store_id": store_id,
                    "task_id": None,
                    "date": business_date,
                    "started_at": started_at,
                    "finished_at": None,
                    "status": "running",
                    "items_found": 0,
                    "items_new": 0,
                    "snapshots_written": 0,
                    "http_requests": 0,
                    "errors": [],
                }
            },
            upsert=True,
        )

        # 3. Завантажити + розпарсити (з пагінацією)
        http = HttpClient()
        scraper = ATBScraper(http_client=http)
        print(f"[fetch] {url} (max_pages={max_pages}, run_id={run_id})")
        try:
            items = await scraper.fetch_catalog(category_slug, max_pages=max_pages)
        except RateLimitedError as e:
            await db.scrape_runs.update_one(
                {"run_id": run_id},
                {
                    "$set": {
                        "finished_at": datetime.now(UTC),
                        "status": "failed",
                        "errors": [str(e)],
                    }
                },
            )
            print(f"[rate] {e} — стоп на ніч")
            sys.exit(2)
        except Exception as e:
            await db.scrape_runs.update_one(
                {"run_id": run_id},
                {
                    "$set": {
                        "finished_at": datetime.now(UTC),
                        "status": "failed",
                        "errors": [str(e)],
                    }
                },
            )
            raise

        # 4. Зберегти сирий JSON: data/raw/atb/{YYYY-MM-DD}/{run_id}.json
        captured_at = datetime.now(UTC)
        out_dir = settings.raw_dir_path / "atb" / business_date
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"{run_id}.json"

        payload = {
            "run_id": run_id,
            "store": "atb",
            "category_external_id": category_slug,
            "url": url,
            "captured_at": captured_at.isoformat(),
            "items": [item.model_dump(mode="json") for item in items],
        }
        out_file.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

        # 5. Нормалізувати, записати store_items і снапшоти цін
        items_new = 0
        snapshots_written = 0
        errors: list[str] = []

        for item in items:
            try:
                (
                    store_item_id,
                    is_new,
                    resolved,
                    unit_price_kop,
                    pack_unit,
                ) = await upsert_store_item(
                    db,
                    store_id=store_id,
                    category_id=category_id,
                    item=item,
                    now=captured_at,
                )
                if is_new:
                    items_new += 1

                written = await write_snapshot(
                    db,
                    run_id=run_id,
                    store_id=store_id,
                    store_item_id=store_item_id,
                    resolved=resolved,
                    unit_price_kop=unit_price_kop,
                    unit=pack_unit,
                    date=business_date,
                    captured_at=captured_at,
                    product_id=None,
                )
                if written:
                    snapshots_written += 1
            except Exception as e:
                errors.append(f"{item.external_id}: {e}")

        # 6. Завершити scrape_run
        if errors and snapshots_written == 0 and items:
            status = "failed"
        elif errors:
            status = "partial"
        else:
            status = "success"

        await db.scrape_runs.update_one(
            {"run_id": run_id},
            {
                "$set": {
                    "finished_at": datetime.now(UTC),
                    "status": status,
                    "items_found": len(items),
                    "items_new": items_new,
                    "snapshots_written": snapshots_written,
                    "errors": errors,
                }
            },
        )

        # 7. Підсумок
        print(f"[raw] {out_file}")
        print(
            f"[done] status={status} found={len(items)} "
            f"new={items_new} snapshots_written={snapshots_written}"
        )
        if errors:
            print(f"[errors] {len(errors)} шт. (перша: {errors[0]})")
    finally:
        await close_db()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Скрапер АТБ: зберегти сирий JSON і записати нормалізовані дані в MongoDB."
    )
    parser.add_argument(
        "--run-id",
        default=None,
        help="ID прогону (за замовчуванням — UUID4). Для ідемпотентних перезапусків.",
    )
    parser.add_argument(
        "--category",
        default=DEFAULT_CATEGORY,
        help=f"Слаг категорії URL (за замовчуванням: {DEFAULT_CATEGORY}).",
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=DEFAULT_MAX_PAGES,
        help=f"Максимум сторінок пагінації (за замовчуванням: {DEFAULT_MAX_PAGES}).",
    )
    args = parser.parse_args()

    run_id = args.run_id or str(uuid.uuid4())
    asyncio.run(scrape(args.category, run_id, args.max_pages))


if __name__ == "__main__":
    main()
