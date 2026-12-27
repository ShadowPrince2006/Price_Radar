"""Контракт скрапера: RawItem + BaseScraper (§7.4 PROJECT_MASTER.md)."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class RawItem(BaseModel):
    """Сира одиниця товару від скрапера.

    Це межа між скрапером і нормалізацією (Етап 2): поля збережені
    «як на сайті», без перетворень. Ціни — у копійках (int), щоб
    уникнути float-округлень.
    """

    external_id: str = Field(..., description="ID товару на сайті магазину")
    name_raw: str = Field(..., description="Назва як на сайті (без нормалізації)")
    url: str = Field(..., description="URL сторінки товару")
    image_url: str | None = Field(default=None, description="URL зображення")

    # Ціни в копійках. regular — обов'язково; discount/event — nullable
    regular_price_kop: int = Field(..., ge=0, description="Базова ціна")
    discount_price_kop: int | None = Field(default=None, ge=0, description="Звичайна знижка")
    event_price_kop: int | None = Field(default=None, ge=0, description="Івент-ціна")

    is_promo: bool = Field(default=False, description="Чи активна якась акція")
    in_stock: bool = Field(default=True, description="Чи є в наявності")

    # Довільні поля на майбутнє (бренд, обсяг, тощо) — нормалізація на Етапі 2
    extra: dict[str, Any] = Field(default_factory=dict)


class BaseScraper(ABC):
    """Абстрактний скрапер мережі. Реалізації: ATBScraper, SilpoScraper."""

    @abstractmethod
    async def fetch_catalog(self, category_external_id: str) -> list[RawItem]:
        """Отримати всі товари категорії з сайту.

        category_external_id — ID категорії на сайті магазину
        (не наш slug, а внутрішній ID мережі).
        """
        ...
