"""Логіка ціноутворення: price_kind і current_price_kop (§4, §7.5)."""

from dataclasses import dataclass
from typing import Literal

PriceKind = Literal["regular", "discount", "event"]


@dataclass(frozen=True, slots=True)
class ResolvedPrice:
    """Нормалізована структура цін товару в копійках."""

    regular_price_kop: int
    discount_price_kop: int | None
    event_price_kop: int | None
    current_price_kop: int
    price_kind: PriceKind

    @property
    def is_promo(self) -> bool:
        """Похідний прапор промо-ціни (не окреме джерело істини)."""
        return self.price_kind != "regular"


def resolve_price(
    regular_price_kop: int,
    discount_price_kop: int | None = None,
    event_price_kop: int | None = None,
) -> ResolvedPrice:
    """Визначити взаємовиключний price_kind та актуальну ціну в копійках.

    Інваріанти (§4):
    - regular_price_kop зберігається завжди;
    - event має пріоритет над discount, якщо ціна нижча за regular;
    - якщо акційна ціна не нижча за базову, вважаємо товар без знижки (regular).
    """
    if regular_price_kop < 0:
        raise ValueError("regular_price_kop не може бути від'ємним")
    if discount_price_kop is not None and discount_price_kop < 0:
        raise ValueError("discount_price_kop не може бути від'ємним")
    if event_price_kop is not None and event_price_kop < 0:
        raise ValueError("event_price_kop не може бути від'ємним")

    if event_price_kop is not None and event_price_kop < regular_price_kop:
        return ResolvedPrice(
            regular_price_kop=regular_price_kop,
            discount_price_kop=None,
            event_price_kop=event_price_kop,
            current_price_kop=event_price_kop,
            price_kind="event",
        )

    if discount_price_kop is not None and discount_price_kop < regular_price_kop:
        return ResolvedPrice(
            regular_price_kop=regular_price_kop,
            discount_price_kop=discount_price_kop,
            event_price_kop=None,
            current_price_kop=discount_price_kop,
            price_kind="discount",
        )

    return ResolvedPrice(
        regular_price_kop=regular_price_kop,
        discount_price_kop=None,
        event_price_kop=None,
        current_price_kop=regular_price_kop,
        price_kind="regular",
    )
