"""Перевірка robots.txt перед стартом скрапера (§6 PROJECT_MASTER.md)."""

import urllib.robotparser
from urllib.parse import urlparse

import aiohttp

from app.core.config import settings


async def can_fetch(url: str, user_agent: str | None = None) -> bool:
    """Чи дозволено збір за robots.txt для даного URL і User-Agent.

    Логіка:
    - 404 на robots.txt → збір дозволено (специфікація robots.txt)
    - мережева помилка → fail-open (дозволяємо), але це рішення має бути в логах
    - інакше → RobotFileParser.can_fetch()
    """
    if user_agent is None:
        user_agent = settings.user_agent

    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(robots_url, timeout=aiohttp.ClientTimeout(total=15)) as response:
                if response.status == 404:
                    return True
                response.raise_for_status()
                robots_content = await response.text()
    except aiohttp.ClientError:
        # Мережева проблема — не блокуємо збір, але це варто залогувати
        return True

    parser = urllib.robotparser.RobotFileParser()
    parser.parse(robots_content.splitlines())
    return parser.can_fetch(user_agent, url)
