"""CLI скрапера АТБ (Етап 1).

Запуск з backend/:
    python -m scripts.scrape_atb
    python -m scripts.scrape_atb --run-id my-custom-id
    python -m scripts.scrape_atb --category mineralna-i-pitna-voda
    python -m scripts.scrape_atb --max-pages 5

Що робить:
  1. Перевіряє robots.txt (can_fetch) — §6.
  2. Тягне HTML категорії через HttpClient (rate limit, UA, backoff),
     проходячи по сторінках ?page=1..N, доки сторінка не порожня.
  3. Парсить у RawItem'и (ATBScraper.parse_catalog).
  4. Зберігає сирий JSON у data/raw/atb/{YYYY-MM-DD}/{run_id}.json.

Опційний --run-id дозволяє ідемпотентний перезапуск (§5, §7.4):
   — з тим самим run_id отримаєте той самий файл, перезапишеться.
"""

import argparse
import asyncio
import json
import sys
import uuid
from datetime import UTC, datetime

from app.core.config import settings
from app.scrapers.atb import ATB_BASE_URL, ATBScraper
from app.scrapers.http_client import HttpClient, RateLimitedError
from app.scrapers.robots import can_fetch

# Слаг категорії «Питна вода» на сайті АТБ (з фікстури)
DEFAULT_CATEGORY = "mineralna-i-pitna-voda"
# Запобіжник проти нескінченної пагінації (за замовчуванням)
DEFAULT_MAX_PAGES = 20


async def scrape(category_slug: str, run_id: str, max_pages: int) -> None:
    """Виконати один прогін скрапера і зберегти сирий JSON."""
    url = f"{ATB_BASE_URL}/catalog/{category_slug}"

    # 1. robots.txt — §6: перевіряємо ПЕРЕД стартом збору
    print(f"[robots] перевірка {url} ...")
    if not await can_fetch(url):
        print("[robots] ЗАБОРОНЕНО robots.txt — перериваю")
        sys.exit(1)
    print("[robots] OK")

    # 2. Завантажити + розпарсити (з пагінацією)
    http = HttpClient()
    scraper = ATBScraper(http_client=http)
    print(f"[fetch] {url} (max_pages={max_pages})")
    try:
        items = await scraper.fetch_catalog(category_slug, max_pages=max_pages)
    except RateLimitedError as e:
        # §6: на 403/429 — стоп і алерт. Тут просто виходимо з кодом 2.
        print(f"[rate] {e} — стоп на ніч")
        sys.exit(2)

    # 3. Зберегти сирий JSON: data/raw/atb/{YYYY-MM-DD}/{run_id}.json
    today = datetime.now().astimezone().strftime("%Y-%m-%d")
    out_dir = settings.raw_dir_path / "atb" / today
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{run_id}.json"

    payload = {
        "run_id": run_id,
        "store": "atb",
        "category_external_id": category_slug,
        "url": url,
        "captured_at": datetime.now(UTC).isoformat(),
        "items": [item.model_dump(mode="json") for item in items],
    }
    out_file.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 4. Підсумок
    print(f"[done] {len(items)} items -> {out_file}")
    print("[sample] перші 5:")
    for item in items[:5]:
        print(
            f"  - {item.external_id}: {item.name_raw} | "
            f"{item.regular_price_kop} kop"
            + (f" (promo {item.discount_price_kop})" if item.is_promo else "")
        )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Скрапер АТБ: зберегти сирий JSON категорії «Питна вода»."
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
