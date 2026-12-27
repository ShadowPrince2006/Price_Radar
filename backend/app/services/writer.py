"""Запис нормалізованих store_items та ідемпотентних price_snapshots (§4, §7.5)."""

from datetime import UTC, datetime
from typing import Any

from app.domain.normalization import (
    compute_unit_price,
    is_private_label,
    normalize_name,
    parse_brand,
    parse_pack,
    parse_variant,
)
from app.domain.pricing import ResolvedPrice, resolve_price
from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase

from app.scrapers.base import RawItem


def normalize_from_name_raw(name_raw: str, extra_brand: str | None = None) -> dict[str, Any]:
    """Отримати всі нормалізовані атрибути товару з name_raw.

    Винесено в окрему функцію для повторного використання в recompute (§4).
    """
    pack_size, pack_unit = parse_pack(name_raw)
    brand = parse_brand(name_raw, extra_brand=extra_brand)
    return {
        "name_norm": normalize_name(name_raw),
        "brand": brand,
        "line": None,
        "pack_size": pack_size,
        "pack_unit": pack_unit,
        "variant": parse_variant(name_raw),
        "is_private_label": is_private_label(brand),
    }


async def upsert_store_item(
    db: AsyncDatabase[dict[str, Any]],
    *,
    store_id: ObjectId,
    category_id: ObjectId,
    item: RawItem,
    now: datetime | None = None,
) -> tuple[ObjectId, bool, ResolvedPrice, int | None, str | None]:
    """Створити або оновити запис у store_items за (store_id, external_id).

    Повертає (store_item_id, is_new, resolved_price, unit_price_kop, pack_unit).
    """
    ts = now or datetime.now(UTC)
    extra_brand = item.extra.get("brand") if isinstance(item.extra, dict) else None
    norm = normalize_from_name_raw(
        item.name_raw,
        extra_brand=str(extra_brand) if extra_brand else None,
    )
    resolved = resolve_price(
        regular_price_kop=item.regular_price_kop,
        discount_price_kop=item.discount_price_kop,
        event_price_kop=item.event_price_kop,
    )
    unit_price_kop = compute_unit_price(resolved.current_price_kop, norm["pack_size"])

    filter_doc = {
        "store_id": store_id,
        "external_id": item.external_id,
    }
    set_doc = {
        "store_id": store_id,
        "category_id": category_id,
        "external_id": item.external_id,
        "name_raw": item.name_raw,
        "name_norm": norm["name_norm"],
        "brand": norm["brand"],
        "line": norm["line"],
        "pack_size": norm["pack_size"],
        "pack_unit": norm["pack_unit"],
        "variant": norm["variant"],
        "is_private_label": norm["is_private_label"],
        "url": item.url,
        "image_url": item.image_url,
        "is_active": True,
        "in_stock": item.in_stock,
        "price_kind": resolved.price_kind,
        "regular_price_kop": resolved.regular_price_kop,
        "discount_price_kop": resolved.discount_price_kop,
        "event_price_kop": resolved.event_price_kop,
        "current_price_kop": resolved.current_price_kop,
        "unit_price_kop": unit_price_kop,
        "last_seen": ts,
        "updated_at": ts,
    }

    result = await db.store_items.update_one(
        filter_doc,
        {
            "$set": set_doc,
            "$setOnInsert": {"first_seen": ts},
        },
        upsert=True,
    )

    if result.upserted_id is not None:
        return result.upserted_id, True, resolved, unit_price_kop, norm["pack_unit"]

    existing = await db.store_items.find_one(filter_doc, {"_id": 1})
    if existing is None:
        raise RuntimeError(f"Не вдалося знайти store_item після upsert: {item.external_id}")
    return existing["_id"], False, resolved, unit_price_kop, norm["pack_unit"]


async def write_snapshot(
    db: AsyncDatabase[dict[str, Any]],
    *,
    run_id: str,
    store_id: ObjectId,
    store_item_id: ObjectId,
    resolved: ResolvedPrice,
    unit_price_kop: int | None,
    unit: str | None,
    date: str,
    captured_at: datetime | None = None,
    product_id: ObjectId | None = None,
) -> bool:
    """Append-only ідемпотентний запис снапшота ціни за (run_id, store_item_id).

    Повертає True, якщо створено новий снапшот, і False, якщо він уже існував.
    """
    ts = captured_at or datetime.now(UTC)
    snapshot_doc = {
        "product_id": product_id,
        "store_id": store_id,
        "store_item_id": store_item_id,
        "run_id": run_id,
        "date": date,
        "captured_at": ts,
        "regular_price_kop": resolved.regular_price_kop,
        "discount_price_kop": resolved.discount_price_kop,
        "event_price_kop": resolved.event_price_kop,
        "price_kind": resolved.price_kind,
        "unit_price_kop": unit_price_kop,
        "unit": unit,
        "currency": "UAH",
    }

    result = await db.price_snapshots.update_one(
        {"run_id": run_id, "store_item_id": store_item_id},
        {"$setOnInsert": snapshot_doc},
        upsert=True,
    )
    return result.upserted_id is not None
