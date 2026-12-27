"""Скрапер АТБ (Етап 1).

Парсить HTML категорії «Питна вода» з сайту atbmarket.com у RawItem'и.
Селектори — за реальною фікстурою backend/fixtures/atb/category.html:

  article.catalog-item                     → контейнер картки
  .b-addToCart[data-productid]              → external_id (унікальний ID)
  .catalog-item__title a                    → name_raw + url
  img.catalog-item__img                     → image_url
  data.product-price__top[value]            → поточна ціна (грн)
  data.product-price__bottom[value]         → базова ціна (грн), якщо акція
  .b-addToCart[data-brand]                  → бренд (бонус для метчингу)

Пагінація: ATB віддає сторінки через ?page=N (сторінка 1 — без параметра).
fetch_catalog() проходить по сторінках, доки не отримає порожню сторінку
або не досягне max_pages.
"""

from bs4 import BeautifulSoup
from bs4.element import Tag

from app.scrapers.base import BaseScraper, RawItem
from app.scrapers.http_client import HttpClient

# Базовий домен (використовується для нормалізації відносних посилань)
ATB_BASE_URL = "https://www.atbmarket.com"


class ATBScraper(BaseScraper):
    """Скрапер мережі АТБ. Див. docstring модуля — там вся логіка селекторів."""

    def __init__(self, http_client: HttpClient | None = None) -> None:
        # http_client не потрібен для parse_catalog() — тому optional.
        # Потрібен лише для fetch_catalog().
        self.http_client = http_client

    async def fetch_catalog(self, category_external_id: str, max_pages: int = 20) -> list[RawItem]:
        """Отримати всі товари категорії з живого сайту (з пагінацією).

        category_external_id — слаг URL, напр. "mineralna-i-pitna-voda".
        max_pages — запобіжник, щоб не зациклитися, якщо сайт віддає
        нескінченні сторінки (за замовчуванням 20).

        Логіка пагінації:
          - сторінка 1: /catalog/<slug>
          - сторінка N ≥ 2: /catalog/<slug>?page=N
          - зупинка: порожня сторінка (0 карток) або досягнуто max_pages
        """
        if self.http_client is None:
            raise RuntimeError("HttpClient не передано в ATBScraper — fetch_catalog недоступний")

        all_items: list[RawItem] = []

        for page in range(1, max_pages + 1):
            # Сторінка 1 — без ?page, щоб не дублювати параметр
            if page == 1:
                url = f"{ATB_BASE_URL}/catalog/{category_external_id}"
            else:
                url = f"{ATB_BASE_URL}/catalog/{category_external_id}?page={page}"

            html = await self.http_client.get(url)
            page_items = self.parse_catalog(html)

            # Порожня сторінка — далі товарів немає → виходимо
            if not page_items:
                break

            all_items.extend(page_items)

        return all_items

    def parse_catalog(self, html: str) -> list[RawItem]:
        """Розібрати HTML у список RawItem'ів. Чиста функція — без мережі.

        Використовується і в fetch_catalog (після завантаження),
        і в contract-тестах (на збереженій фікстурі).
        """
        soup = BeautifulSoup(html, "html.parser")
        items: list[RawItem] = []
        for article in soup.select("article.catalog-item"):
            item = self._parse_card(article)
            if item is not None:
                items.append(item)
        return items

    def _parse_card(self, article: Tag) -> RawItem | None:
        """Розібрати одну картку. Повертає None, якщо не вистачає критичних полів."""
        # ─── external_id + brand (обидва з .b-addToCart) ────────
        cart = article.select_one(".b-addToCart")
        if cart is None:
            return None
        external_id = cart.get("data-productid")
        if not external_id:
            return None
        brand_attr = cart.get("data-brand") or ""

        # ─── name_raw + url ────────────────────────────────────
        title_link = article.select_one(".catalog-item__title a")
        if title_link is None:
            return None
        name_raw = title_link.get_text(strip=True)
        href = title_link.get("href", "")
        if not name_raw or not href:
            return None
        url = self._build_url(str(href))

        # ─── image_url (не критично — може бути None) ──────────
        img = article.select_one("img.catalog-item__img")
        image_url = str(img.get("src")) if img and img.get("src") else None

        # ─── ціни ──────────────────────────────────────────────
        top_data = article.select_one("data.product-price__top")
        if top_data is None:
            return None  # без поточної ціни товар нецікавий
        top_kop = self._price_uah_to_kop(top_data.get("value"))
        if top_kop is None:
            return None

        # .product-price__bottom = перекреслена базова (лише якщо акція)
        bottom_data = article.select_one("data.product-price__bottom")
        bottom_kop = (
            self._price_uah_to_kop(bottom_data.get("value")) if bottom_data is not None else None
        )

        if bottom_kop is not None:
            # Акція: top = поточна (discount), bottom = базова (regular)
            regular_price_kop = bottom_kop
            discount_price_kop = top_kop
            is_promo = True
        else:
            # Без акції: top = звичайна ціна
            regular_price_kop = top_kop
            discount_price_kop = None
            is_promo = False

        # ─── in_stock (консервативно: є ціна → True) ───────────
        in_stock = True

        return RawItem(
            external_id=str(external_id),
            name_raw=name_raw,
            url=url,
            image_url=image_url,
            regular_price_kop=regular_price_kop,
            discount_price_kop=discount_price_kop,
            event_price_kop=None,
            is_promo=is_promo,
            in_stock=in_stock,
            extra={"brand": brand_attr} if brand_attr else {},
        )

    @staticmethod
    def _build_url(href: str) -> str:
        """Відносне посилання /product/... → абсолютний URL."""
        if href.startswith("http"):
            return href
        if not href.startswith("/"):
            href = "/" + href
        return f"{ATB_BASE_URL}{href}"

    @staticmethod
    def _price_uah_to_kop(value: str | None) -> int | None:
        """Перетворити рядок «27.80» (грн) на 2780 (копійки).

        round() уникає float-дрейфу: 27.80*100 = 2780.0000000000005 → 2780.
        """
        if value is None:
            return None
        try:
            return round(float(value) * 100)
        except (ValueError, TypeError):
            return None
