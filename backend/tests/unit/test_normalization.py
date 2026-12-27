"""Unit-тести нормалізації та ціноутворення (§7.5)."""

import pytest
from app.domain.normalization import (
    compute_unit_price,
    is_private_label,
    normalize_name,
    parse_brand,
    parse_pack,
    parse_variant,
)
from app.domain.pricing import resolve_price

from app.services.writer import normalize_from_name_raw


def test_normalize_name_cleans_quotes_dashes_spaces_and_yi() -> None:
    raw = "Вода   мінеральна «Київська» –  негазована  1,5 л"
    assert normalize_name(raw) == "вода мінеральна киівська негазована 1,5 л"


@pytest.mark.parametrize(
    ("name", "expected_size", "expected_unit"),
    [
        ("Вода мінеральна Моршинська негазована 1,5 л", 1.5, "l"),
        ("Вода Моршинська слабогазована 0,5 л", 0.5, "l"),
        ("Вода Карпатська Джерельна сильногазована 2л", 2.0, "l"),
        ("Вода питна Моршинська Спортик негазована 0,33 л", 0.33, "l"),
        ("Вода мінеральна Боржомі сильногазована 500 мл", 0.5, "l"),
        ("Вода Evian негазована 330 ml", 0.33, "l"),
        ("Вода Моршинська негазована 6 л", 6.0, "l"),
        ("Вода Миргородська сильногазована 1,5 l", 1.5, "l"),
        ("Крупа гречана Своя Лінія 900 г", 0.9, "kg"),
        ("Сіль морська харчова 500 гр", 0.5, "kg"),
        ("Цукор білий кристалічний 1 кг", 1.0, "kg"),
        ("Вода мінеральна без зазначення обсягу", None, None),
    ],
)
def test_parse_pack(name: str, expected_size: float | None, expected_unit: str | None) -> None:
    assert parse_pack(name) == (expected_size, expected_unit)


@pytest.mark.parametrize(
    ("name", "expected_variant"),
    [
        ("Вода мінеральна Моршинська негазована 1,5 л", "still"),
        ("Вода Карпатська Джерельна без газу 1 л", "still"),
        ("Вода питна Аляска н/г 6 л", "still"),
        ("Вода мінеральна Моршинська газована 1,5 л", "sparkling"),
        ("Вода Моршинська слабогазована 0,5 л", "sparkling"),
        ("Вода Миргородська сильногазована 1,5 л", "sparkling"),
        ("Вода Боржомі с/г 0,5 л", "sparkling"),
        ("Напій Моршинська плюс Pine Water 0,5 л", "flavored:pine"),
        ("Вода Моршинська слабогазована зі смаком лимону 0,5 л", "flavored:lemon"),
        ("Вода BonAqua негазована зі смаком м'яти 0,5 л", "flavored:mint"),
        ("Вода Моршинська негазована зі смаком малини 0,5 л", "flavored:raspberry"),
        ("Вода питна очищена 1,5 л", None),
    ],
)
def test_parse_variant(name: str, expected_variant: str | None) -> None:
    assert parse_variant(name) == expected_variant


@pytest.mark.parametrize(
    ("name", "extra_brand", "expected_brand"),
    [
        ("Вода мінеральна Моршинська негазована 1,5 л", None, "Моршинська"),
        ("Вода Карпатська Джерельна сильногазована 1,5 л", None, "Карпатська Джерельна"),
        ("Вода мінеральна Миргородська 1,5 л", None, "Миргородська"),
        ("Вода Borjomi сильногазована 0,5 л", None, "Боржомі"),
        ("Вода Бонаква негазована 1 л", None, "BonAqua"),
        ("Вода питна Розумний вибір негазована 1,5 л", None, "Розумний вибір"),
        ("Вода мінеральна 1,5 л", "Моршинська", "Моршинська"),
        ("Вода мінеральна 1,5 л", "Локальний Бренд", "Локальний Бренд"),
        ("Вода питна без бренду 1 л", None, None),
    ],
)
def test_parse_brand(name: str, extra_brand: str | None, expected_brand: str | None) -> None:
    assert parse_brand(name, extra_brand=extra_brand) == expected_brand


def test_is_private_label() -> None:
    assert is_private_label("Розумний вибір") is True
    assert is_private_label("Своя Лінія") is True
    assert is_private_label("Моршинська") is False
    assert is_private_label(None) is False


def test_compute_unit_price() -> None:
    assert compute_unit_price(2780, 1.5) == 1853
    assert compute_unit_price(2450, 0.5) == 4900
    assert compute_unit_price(2450, None) is None
    assert compute_unit_price(2450, 0) is None


def test_resolve_price_states() -> None:
    regular = resolve_price(2780)
    assert regular.price_kind == "regular"
    assert regular.current_price_kop == 2780
    assert regular.is_promo is False

    discount = resolve_price(2780, discount_price_kop=2290)
    assert discount.price_kind == "discount"
    assert discount.current_price_kop == 2290
    assert discount.regular_price_kop == 2780
    assert discount.is_promo is True

    event = resolve_price(2780, discount_price_kop=2290, event_price_kop=1990)
    assert event.price_kind == "event"
    assert event.current_price_kop == 1990
    assert event.discount_price_kop is None
    assert event.is_promo is True

    # Якщо "знижка" не нижча за базову — трактуємо як regular
    non_promo = resolve_price(2780, discount_price_kop=2780)
    assert non_promo.price_kind == "regular"
    assert non_promo.discount_price_kop is None
    assert non_promo.is_promo is False


def test_normalize_from_name_raw_morshynska_gate() -> None:
    result = normalize_from_name_raw(
        "Вода мінеральна «Моршинська» негазована 1,5 л",
        extra_brand="Моршинська",
    )
    assert result["brand"] == "Моршинська"
    assert result["pack_size"] == 1.5
    assert result["pack_unit"] == "l"
    assert result["variant"] == "still"
    assert result["is_private_label"] is False
