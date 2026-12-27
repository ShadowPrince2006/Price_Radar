"""Нормалізація назв, фасування, варіантів, брендів і ціни за одиницю (§4, §7.5)."""

import re

# Лапки видаляємо, різні види дефісів уніфікуємо, `ї` приводимо до `і`.
_QUOTES_RE = re.compile(r'[«»„“”"]')
_APOSTROPHE_RE = re.compile(r"[’`ʼ]")
_DASHES_RE = re.compile(r"[–—−]")
_SPACED_DASH_RE = re.compile(r"\s+-\s+")
_WHITESPACE_RE = re.compile(r"\s+")

# Сирі одиниці: ml/l/g/kg (укр/англ). Дволітерні перевіряються раніше за однолітерні.
_PACK_RE = re.compile(
    r"(?<!\d)(\d+(?:[.,]\d+)?)\s*(мл|ml|кг|kg|гр|л|l|г|g)(?![a-zа-яіїєґ])",
    re.IGNORECASE,
)

# Смаки перевіряємо ПЕРШИМИ, щоб ароматизована вода не потрапляла у звичайну still/sparkling.
_FLAVOR_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"лимон|lemon", "lemon"),
    (r"лайм|lime", "lime"),
    (r"м'?ят|mint", "mint"),
    (r"яблук|яблуч|apple", "apple"),
    (r"грейпфрут|grapefruit", "grapefruit"),
    (r"малин|raspberry", "raspberry"),
    (r"апельсин|orange", "orange"),
    (r"полуниц|strawberry", "strawberry"),
    (r"персик|peach", "peach"),
    (r"вишн|cherry", "cherry"),
    (r"гранат|pomegranate", "pomegranate"),
    (r"манго|mango", "mango"),
    (r"смородин|currant", "currant"),
    (r"ожин|blackberry", "blackberry"),
    (r"цитрус|citrus", "citrus"),
    (r"імбир|ginger", "ginger"),
    (r"соснов|хво[їі]|pine", "pine"),
)
_GENERIC_FLAVOR_RE = re.compile(r"(?:зі|з)\s+смаком\s+([a-zа-яіїєґ']+)")

# `still` перевіряємо ДО `sparkling`, бо слово «негазована» містить «газована».
_STILL_RE = re.compile(
    r"(?<![a-zа-яіїєґ])(?:негазован\w*|не\s+газован\w*|негаз\w*|без\s+газу|н/г|still)(?![a-zа-яіїєґ])"
)
_SPARKLING_RE = re.compile(
    r"(?<![a-zа-яіїєґ])"
    r"(?:сильногазован\w*|слабогазован\w*|середньогазован\w*|газован\w*"
    r"|сильногаз\w*|слабогаз\w*|з\s+газом|с/г|sparkling)"
    r"(?![a-zа-яіїєґ])"
)

# Канонічні бренди та їхні варіанти написання.
_BRAND_ALIASES: dict[str, tuple[str, ...]] = {
    "Моршинська": ("моршинська", "моршинская", "morshynska"),
    "Карпатська Джерельна": (
        "карпатська джерельна",
        "карпатская джерельная",
        "karpatska dzherelna",
    ),
    "Миргородська": ("миргородська", "миргородская", "myrhorodska"),
    "Поляна Квасова": ("поляна квасова", "polyana kvasova"),
    "Боржомі": ("боржомі", "боржоми", "borjomi"),
    "BonAqua": ("bonaqua", "бонаква"),
    "Аляска": ("аляска", "alaska"),
    "Трускавецька": ("трускавецька", "трускавецкая", "truskavetska"),
    "Лужанська": ("лужанська", "лужанская", "luzhanska"),
    "Свалява": ("свалява", "svalyava"),
    "Шаянська": ("шаянська", "шаянская", "shayanska"),
    "Бювет": ("бювет", "buvet"),
    "Аква Няня": ("аква няня", "акваняня", "aqua nyanya"),
    "Малятко": ("малятко", "malyatko"),
    "Оболонська": ("оболонська", "оболонская", "obolonska"),
    "Знаменівська": ("знаменівська", "знаменовская"),
    "Крайна": ("крайна", "krayna"),
    "Берегиня": ("берегиня",),
    "Evian": ("evian", "евіан"),
    "Perrier": ("perrier", "пер'є", "перє"),
    "Vittel": ("vittel", "віттель"),
    "Розумний вибір": ("розумний вибір", "умный выбор"),
    "Своя Лінія": ("своя лінія", "своя линия"),
    "Премія": ("премія", "премия", "premia"),
    "Повна Чаша": ("повна чаша", "полная чаша"),
}

PRIVATE_LABEL_BRANDS: frozenset[str] = frozenset(
    {
        "Розумний вибір",
        "Своя Лінія",
        "Премія",
        "Повна Чаша",
    }
)


def normalize_name(name: str) -> str:
    """Нормалізувати назву товару.

    Правила:
    - нижній регістр;
    - `ї` → `і`;
    - видалення лапок, уніфікація апострофів і дефісів;
    - стискання повторюваних пробілів.
    """
    text = name.lower().replace("ї", "і")
    text = _QUOTES_RE.sub(" ", text)
    text = _APOSTROPHE_RE.sub("'", text)
    text = _DASHES_RE.sub("-", text)
    text = _SPACED_DASH_RE.sub(" ", text)
    return _WHITESPACE_RE.sub(" ", text).strip()


# Попередньо нормалізуємо аліаси й сортуємо від довших до коротших,
# щоб складені бренди матчилися раніше за коротші слова.
_NORMALIZED_BRAND_RULES: list[tuple[str, re.Pattern[str]]] = sorted(
    [
        (
            canonical,
            re.compile(
                rf"(?<![a-zа-яіїєґ0-9]){re.escape(normalize_name(alias))}(?![a-zа-яіїєґ0-9])"
            ),
        )
        for canonical, aliases in _BRAND_ALIASES.items()
        for alias in aliases
    ],
    key=lambda pair: len(pair[1].pattern),
    reverse=True,
)


def parse_pack(name: str) -> tuple[float | None, str | None]:
    """Витягти нормалізовані (pack_size, pack_unit) із назви.

    Нормалізований pack_unit — лише 'l' або 'kg' (ml → l, g → kg).
    """
    match = _PACK_RE.search(name)
    if match is None:
        return None, None

    raw_value, raw_unit = match.group(1), match.group(2).lower()
    value = float(raw_value.replace(",", "."))
    if value <= 0:
        return None, None

    if raw_unit in ("л", "l"):
        return round(value, 6), "l"
    if raw_unit in ("мл", "ml"):
        return round(value / 1000, 6), "l"
    if raw_unit in ("кг", "kg"):
        return round(value, 6), "kg"
    if raw_unit in ("г", "гр", "g"):
        return round(value / 1000, 6), "kg"
    return None, None


def parse_variant(name: str) -> str | None:
    """Визначити варіант води: 'still', 'sparkling', 'flavored:<smth>' або None."""
    norm = normalize_name(name)

    for pattern, flavor_slug in _FLAVOR_PATTERNS:
        if re.search(pattern, norm):
            return f"flavored:{flavor_slug}"

    generic_flavor = _GENERIC_FLAVOR_RE.search(norm)
    if generic_flavor is not None:
        return f"flavored:{generic_flavor.group(1)}"

    if _STILL_RE.search(norm):
        return "still"

    if _SPARKLING_RE.search(norm):
        return "sparkling"

    return None


def parse_brand(name: str, extra_brand: str | None = None) -> str | None:
    """Визначити канонічний бренд за відомими брендами або атрибутом скрапера."""
    if extra_brand:
        extra_norm = normalize_name(extra_brand)
        for canonical, pattern in _NORMALIZED_BRAND_RULES:
            if pattern.search(extra_norm):
                return canonical

    name_norm = normalize_name(name)
    for canonical, pattern in _NORMALIZED_BRAND_RULES:
        if pattern.search(name_norm):
            return canonical

    if extra_brand and extra_brand.strip():
        return extra_brand.strip()

    return None


def is_private_label(brand: str | None) -> bool:
    """Перевірити, чи належить бренд до власних торгових марок мереж."""
    return brand in PRIVATE_LABEL_BRANDS


def compute_unit_price(price_kop: int, pack_size: float | None) -> int | None:
    """Обчислити ціну в копійках за 1 л або 1 кг."""
    if pack_size is None or pack_size <= 0 or price_kop < 0:
        return None
    return round(price_kop / pack_size)
