"""Налаштування застосунку з .env (§3, §14.1 PROJECT_MASTER.md).

Settings читається один раз при імпорті — далі по всьому коду використовуємо
готовий сінглтон `settings`. 14 полів — рівно ті, що в .env.example.
"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Корінь репозиторію. __file__ = backend/app/core/config.py, тому:
#   parents[0] = backend/app/core
#   parents[1] = backend/app
#   parents[2] = backend
#   parents[3] = корінь репозиторію
REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Значення за замовчуванням = те, що в .env.example."""

    # шукаємо .env у корені репо (не в backend/, не в core/) — §10, ризики
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",  # зайві змінні в .env не ламають запуск
    )

    # ─── MongoDB ────────────────────────────────────────────
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "price_radar"

    # ─── Збір даних (етика скрапінгу, §6) ───────────────────
    user_agent: str = (
        "PriceRadarUA/0.1 (student project; +https://github.com/PriceRadarUA/price-radar-core)"
    )
    rate_limit_seconds: float = 2.0
    max_concurrency: int = 2
    use_proxy: bool = False
    proxy_url: str = ""

    # ─── Сесії та адмінка (§6) ──────────────────────────────
    session_ttl_hours: int = 12
    cookie_secure: bool = False
    admin_email: str = "admin@example.com"
    admin_password: str = ""

    # ─── Шляхи, CORS, режим ─────────────────────────────────
    raw_dir: str = "data/raw"
    cors_origins: str = "http://localhost:5173"
    env: str = "dev"

    @property
    def raw_dir_path(self) -> Path:
        """Абсолютний шлях до RAW_DIR від кореня репо (§3, §10).

        Чому property: у .env зберігаємо відносний шлях (data/raw), але
        скрипти можуть запускатися з різних cwd — тому будуємо від REPO_ROOT.
        """
        return REPO_ROOT / self.raw_dir


# Сінглтон: один об'єкт на процес, читається при імпорті.
# Якщо .env немає — використовуються defaults (тести працюють без .env).
settings = Settings()
