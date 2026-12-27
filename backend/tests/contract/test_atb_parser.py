"""Contract-тест парсера АТБ (Етап 1 — основа для Етапу 8).

Перевіряє, що ATBScraper.parse_catalog() коректно розбирає збережену
фікстуру category.html. Тест НЕ ходить у мережу — тільки читає файл.

Що перевіряємо (відповідає реальному HTML з фікстури):
  - картки розпізнані (>= 5)
  - серед них є «Моршинська»
  - конкретний товар (data-productid=17519) розібрано правильно:
    external_id, name, prices (top=27.80 → discount, bottom=30.90 → regular),
    is_promo=True, brand="Моршинська", url веде на /product/...
"""

from pathlib import Path

from app.scrapers.atb import ATBScraper

# Фікстура лежить у backend/fixtures/atb/category.html.
# __file__ = backend/tests/contract/test_atb_parser.py
# parents[2] = backend/
FIXTURE = Path(__file__).resolve().parents[2] / "fixtures" / "atb" / "category.html"


def _load_items():
    html = FIXTURE.read_text(encoding="utf-8")
    # http_client=None — parse_catalog() мережу не використовує
    return ATBScraper(http_client=None).parse_catalog(html)


def test_fixture_exists() -> None:
    """Фікстура на місці й не порожня — інакше решта тестів безглузда."""
    assert FIXTURE.exists(), f"Немає фікстури: {FIXTURE}"
    assert FIXTURE.stat().st_size > 100_000, "Фікстура підозріло маленька"


def test_parses_multiple_items() -> None:
    """Парсер знаходить ≥5 товарів у категорії."""
    items = _load_items()
    assert len(items) >= 5, f"Знайдено лише {len(items)} товарів"


def test_morshynska_present() -> None:
    """У фікстурі є кілька Моршинських.

    Фікстура збережена з пошуком ?query=вода, тому там лише 4 Моршинські.
    Гейт «≥5» стосується живого прогону без query — перевіряється окремо.
    """
    items = _load_items()
    morshynska = [it for it in items if "Моршинська" in it.name_raw]
    assert len(morshynska) >= 4, (
        f"Знайдено лише {len(morshynska)} Моршинських у фікстурі — очікували ≥4"
    )


def test_known_item_prices_and_fields() -> None:
    """Конкретний товар з фікстури (data-productid=17519) розібрано правильно."""
    items = _load_items()
    by_id = {it.external_id: it for it in items}
    it = by_id.get("17519")
    assert it is not None, "Не знайдено товар 17519 у фікстурі"

    # Назва з title
    assert "Моршинська" in it.name_raw
    assert "1,5л" in it.name_raw or "1.5л" in it.name_raw or "1,5" in it.name_raw

    # URL — веде на /product/...
    assert it.url.startswith("https://www.atbmarket.com/product/")

    # Зображення
    assert it.image_url is not None and it.image_url.startswith("https://")

    # Ціни: top=27.80 (поточна, discount), bottom=30.90 (базова, regular)
    assert it.regular_price_kop == 3090
    assert it.discount_price_kop == 2780
    assert it.is_promo is True

    # Бренд з data-brand
    assert it.extra.get("brand") == "Моршинська"
