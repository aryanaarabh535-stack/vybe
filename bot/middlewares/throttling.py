from time import monotonic
from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate: float = 1.0) -> None:
        self.rate = rate
        self._last: dict[tuple[int, str], float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user = data.get("event_from_user")
        handler_obj = data.get("handler")
        if tg_user is None or handler_obj is None:
            return await handler(event, data)

        key = (tg_user.id, str(handler_obj.callback))
        now = monotonic()
        last = self._last.get(key)
        if last is not None and now - last < self.rate:
            return None
        self._last[key] = now
        return await handler(event, data)
