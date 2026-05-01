from datetime import UTC, datetime, timedelta

from app.core.config import get_settings


class RateLimitExceededError(Exception):
    pass


class RateLimiter:
    def __init__(self) -> None:
        self._memory: dict[str, tuple[int, datetime]] = {}

    async def check(self, *, key: str, limit: int) -> tuple[int, datetime]:
        now = datetime.now(UTC)
        count, reset_at = self._memory.get(key, (0, now + timedelta(minutes=1)))
        if now >= reset_at:
            count = 0
            reset_at = now + timedelta(minutes=1)
        if count >= limit:
            raise RateLimitExceededError
        count += 1
        self._memory[key] = (count, reset_at)
        return count, reset_at

    async def current_usage(self, *, key: str) -> tuple[int, datetime]:
        now = datetime.now(UTC)
        count, reset_at = self._memory.get(key, (0, now + timedelta(minutes=1)))
        if now >= reset_at:
            return 0, now + timedelta(minutes=1)
        return count, reset_at


rate_limiter = RateLimiter()


def rate_limit_key(api_key_id: str) -> str:
    settings = get_settings()
    return f"{settings.environment}:gateway:{api_key_id}"
