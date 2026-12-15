from aiogram.filters import BaseFilter
from aiogram.types import TelegramObject

from bot.config import get_settings


class IsAdmin(BaseFilter):
    async def __call__(self, event: TelegramObject) -> bool:
        user = getattr(event, "from_user", None)
        if user is None:
            return False
        return get_settings().is_admin(user.id)
