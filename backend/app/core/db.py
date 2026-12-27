"""Підключення до MongoDB (async PyMongo) та ініціалізація індексів (§4, §7.5)."""

from typing import Any

from pymongo import ASCENDING, AsyncMongoClient, IndexModel
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import settings

_client: AsyncMongoClient[dict[str, Any]] | None = None


def get_client() -> AsyncMongoClient[dict[str, Any]]:
    """Повернути сінглтон AsyncMongoClient (лінива ініціалізація)."""
    global _client
    if _client is None:
        _client = AsyncMongoClient(settings.mongo_uri)
    return _client


def get_db() -> AsyncDatabase[dict[str, Any]]:
    """Повернути об'єкт бази даних із налаштувань."""
    return get_client()[settings.mongo_db]


async def close_db() -> None:
    """Коректно закрити з'єднання з MongoDB."""
    global _client
    if _client is not None:
        await _client.close()
        _client = None


async def init_indexes(db: AsyncDatabase[dict[str, Any]]) -> None:
    """Ідемпотентно створити всі індекси проєкту згідно з §4 PROJECT_MASTER.md."""
    await db.stores.create_indexes(
        [
            IndexModel([("slug", ASCENDING)], unique=True),
        ]
    )

    await db.categories.create_indexes(
        [
            IndexModel([("slug", ASCENDING)], unique=True),
        ]
    )

    await db.store_items.create_indexes(
        [
            IndexModel([("store_id", ASCENDING), ("external_id", ASCENDING)], unique=True),
            IndexModel([("name_norm", ASCENDING)]),
            IndexModel([("store_id", ASCENDING), ("is_active", ASCENDING)]),
            IndexModel([("brand", ASCENDING), ("pack_size", ASCENDING), ("variant", ASCENDING)]),
        ]
    )

    await db.products.create_indexes(
        [
            IndexModel([("name_norm", ASCENDING)]),
            IndexModel([("category_id", ASCENDING)]),
            IndexModel([("brand", ASCENDING)]),
            IndexModel([("search_ngrams", ASCENDING)]),
        ]
    )

    await db.product_matches.create_indexes(
        [
            IndexModel(
                [("store_item_id", ASCENDING), ("candidate_store_item_id", ASCENDING)],
                unique=True,
            ),
            IndexModel([("status", ASCENDING), ("score", ASCENDING)]),
            IndexModel([("product_id", ASCENDING), ("status", ASCENDING)]),
            IndexModel([("store_item_id", ASCENDING), ("status", ASCENDING)]),
        ]
    )

    await db.price_snapshots.create_indexes(
        [
            IndexModel([("run_id", ASCENDING), ("store_item_id", ASCENDING)], unique=True),
            IndexModel([("product_id", ASCENDING), ("date", ASCENDING)]),
            IndexModel([("store_id", ASCENDING), ("date", ASCENDING)]),
        ]
    )

    await db.scrape_runs.create_indexes(
        [
            IndexModel([("run_id", ASCENDING)], unique=True),
            IndexModel([("store_id", ASCENDING), ("started_at", ASCENDING)]),
        ]
    )

    await db.scrape_tasks.create_indexes(
        [
            IndexModel([("status", ASCENDING), ("priority", ASCENDING), ("created_at", ASCENDING)]),
            IndexModel([("status", ASCENDING), ("next_attempt_at", ASCENDING)]),
        ]
    )

    await db.admin_users.create_indexes(
        [
            IndexModel([("email", ASCENDING)], unique=True),
        ]
    )

    await db.admin_sessions.create_indexes(
        [
            IndexModel([("session_id", ASCENDING)], unique=True),
            IndexModel([("expires_at", ASCENDING)], expireAfterSeconds=0),
        ]
    )
