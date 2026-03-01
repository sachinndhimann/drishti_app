from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(service="notification")


async def send_expo_push_notification(
    expo_push_token: str,
    title: str,
    body: str,
    data: dict[str, Any] | None = None,
) -> bool:
    if not expo_push_token:
        return False

    payload = {
        "to": expo_push_token,
        "sound": "default",
        "title": title,
        "body": body,
        "data": data or {},
    }
    settings = get_settings()
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(settings.expo_push_url, json=payload)
            response.raise_for_status()
        return True
    except Exception as exc:  # noqa: BLE001
        logger.warning("expo_push_failed", error=str(exc))
        return False

