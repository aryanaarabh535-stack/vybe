from typing import Any, Awaitable, Callable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject


class UserMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        tg_user = data.get("event_from_user")
        repo = data.get("repo")
        if tg_user is not None and repo is not None:
            user = await repo.upsert_user(
                tg_user.id, tg_user.username, tg_user.full_name
            )
            data["db_user"] = user
        return await handler(event, data)
