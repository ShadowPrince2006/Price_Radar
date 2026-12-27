"""HTTP-клієнт для скраперів: rate limit, concurrency, retry (§6).

Правила з §6 PROJECT_MASTER.md:
- ≤1 запит / 2 с на домен (RATE_LIMIT_SECONDS)
- ≤2 паралельних HTTP (MAX_CONCURRENCY)
- User-Agent з ідентифікацією проєкту
- на 403/429 — backoff → стоп на ніч; на 5xx — retry
"""

import asyncio
import time

import aiohttp
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import settings


class RateLimitedError(Exception):
    """403/429 — магазин заблокував. Скрапер має зупинити збір і поставити алерт."""


class TransientError(Exception):
    """5xx / мережева помилка — можна спробувати ще раз (backoff)."""


class HttpClient:
    """Асинхронний HTTP-клієнт під правила §6.

    Один екземпляр — один домен (для MVP). Для кількох доменів
    створюйте окремі HttpClient.
    """

    def __init__(
        self,
        rate_limit_seconds: float | None = None,
        max_concurrency: int | None = None,
        user_agent: str | None = None,
        proxy_url: str | None = None,
    ) -> None:
        self.rate_limit_seconds = rate_limit_seconds or settings.rate_limit_seconds
        self.max_concurrency = max_concurrency or settings.max_concurrency
        self.user_agent = user_agent or settings.user_agent
        # Проксі вмикаємо лише якщо явно увімкнено в .env (§6, не для обходу лімітів)
        self.proxy_url = proxy_url or (settings.proxy_url if settings.use_proxy else None)

        # Семафор: ≤2 одночасних in-flight запити
        self._semaphore = asyncio.Semaphore(self.max_concurrency)
        # Лок для серіалізації моментів СТАРТУ запитів (rate limit на старт)
        self._rate_lock = asyncio.Lock()
        self._last_start: float = 0.0

    async def _wait_for_rate_slot(self) -> None:
        """Чекаємо, поки мине rate_limit_seconds з моменту СТАРТУ попереднього запиту.

        Лок тримається тільки під час очікування + оновлення часу — не під час
        самого запиту. Тому concurrency залишається ≤2, а старти рознесені на 2с.
        """
        async with self._rate_lock:
            elapsed = time.monotonic() - self._last_start
            if elapsed < self.rate_limit_seconds:
                await asyncio.sleep(self.rate_limit_seconds - elapsed)
            self._last_start = time.monotonic()

    async def get(self, url: str) -> str:
        """GET з retry. Повертає текст; при 403/429 — RateLimitedError, при 5xx — TransientError."""
        return await self._get_with_retry(url)

    @retry(
        retry=retry_if_exception_type((TransientError, RateLimitedError)),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        reraise=True,  # після 3 спроб — піднімаємо виняток далі
    )
    async def _get_with_retry(self, url: str) -> str:
        async with self._semaphore:
            await self._wait_for_rate_slot()

            headers = {"User-Agent": self.user_agent}
            try:
                # session на кожен запит — просто для MVP; у проді можна винести
                async with aiohttp.ClientSession() as session:
                    async with session.get(
                        url,
                        headers=headers,
                        proxy=self.proxy_url,
                        timeout=aiohttp.ClientTimeout(total=30),
                    ) as response:
                        if response.status in (403, 429):
                            # Специфіка §6: backoff → стоп на ніч → алерт
                            raise RateLimitedError(f"HTTP {response.status} на {url}")
                        if response.status >= 500:
                            raise TransientError(f"HTTP {response.status} на {url}")
                        response.raise_for_status()
                        return await response.text()
            except aiohttp.ClientError as e:
                # Мережева помилка/таймаут — transient, retry допоможе
                raise TransientError(str(e)) from e
