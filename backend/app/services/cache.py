import json
from typing import Any

from redis import Redis

from app.core.config import get_settings


def get_redis_client() -> Redis | None:
    settings = get_settings()
    try:
        return Redis.from_url(settings.redis_url, socket_timeout=1)
    except Exception:  # noqa: BLE001
        return None


def get_cached_json(key: str) -> Any | None:
    client = get_redis_client()
    if not client:
        return None
    try:
        raw = client.get(key)
        if raw is None:
            return None
        return json.loads(raw)
    except Exception:  # noqa: BLE001
        return None


def set_cached_json(key: str, value: Any, ttl_seconds: int = 300) -> None:
    client = get_redis_client()
    if not client:
        return
    try:
        client.setex(key, ttl_seconds, json.dumps(value))
    except Exception:  # noqa: BLE001
        return

