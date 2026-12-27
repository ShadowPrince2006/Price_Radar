"""Ініціалізація MongoDB: індекси та базові довідники stores/categories (§7.5).

Запуск з backend/:
    python -m scripts.init_db
"""

import asyncio

from app.core.config import settings
from app.core.db import close_db, get_db, init_indexes
from app.scrapers.atb import ATB_BASE_URL


async def init_db() -> None:
    """Створити індекси та ідемпотентно заповнити довідники."""
    db = get_db()
    try:
        await init_indexes(db)

        rate_limit_rps = (
            round(1.0 / settings.rate_limit_seconds, 4) if settings.rate_limit_seconds > 0 else 0.5
        )

        stores = [
            {
                "slug": "atb",
                "name": "АТБ",
                "base_url": ATB_BASE_URL,
                "enabled": True,
                "rate_limit_rps": rate_limit_rps,
                "use_proxy": settings.use_proxy,
            },
            {
                "slug": "silpo",
                "name": "Сільпо",
                "base_url": "https://silpo.ua",
                "enabled": True,
                "rate_limit_rps": rate_limit_rps,
                "use_proxy": settings.use_proxy,
            },
        ]

        for store in stores:
            await db.stores.update_one(
                {"slug": store["slug"]},
                {"$set": store},
                upsert=True,
            )

        categories = [
            {
                "slug": "drinking_water",
                "name": "Питна вода",
                "store_category_map": {
                    "atb": "mineralna-i-pitna-voda",
                    "silpo": None,
                },
            },
        ]

        for category in categories:
            await db.categories.update_one(
                {"slug": category["slug"]},
                {"$set": category},
                upsert=True,
            )

        stores_count = await db.stores.count_documents({})
        categories_count = await db.categories.count_documents({})
        print(
            f"[init_db] OK (db={settings.mongo_db}, "
            f"stores={stores_count}, categories={categories_count})"
        )
    finally:
        await close_db()


def main() -> None:
    asyncio.run(init_db())


if __name__ == "__main__":
    main()
