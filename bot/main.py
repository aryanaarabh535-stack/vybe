import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import get_settings
from bot.database.client import close_client, get_db, init_client
from bot.database.repository import Repository
from bot.handlers import admin, errors, history, lookup, profile, start
from bot.middlewares.database import DatabaseMiddleware
from bot.middlewares.throttling import ThrottlingMiddleware
from bot.middlewares.user import UserMiddleware

logger = logging.getLogger(__name__)


async def main() -> None:
    settings = get_settings()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )
    logger.info("Starting bot in %s mode", settings.environment)

    # Mongo is initialized INSIDE the running loop — avoids "attached to a different loop".
    init_client(settings.mongo_uri)
    repo = Repository(get_db(settings.mongo_db))
    await repo.ensure_indexes()
    repo.set_default_credits(settings.default_credits)

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher(storage=MemoryStorage())
    dp["settings"] = settings

    db_mw = DatabaseMiddleware(repo)
    dp.message.outer_middleware(db_mw)
    dp.callback_query.outer_middleware(db_mw)

    dp.message.outer_middleware(UserMiddleware())
    dp.callback_query.outer_middleware(UserMiddleware())

    throttle = ThrottlingMiddleware(settings.throttle_rate)
    dp.message.middleware(throttle)
    dp.callback_query.middleware(throttle)

    dp.include_router(start.router)
    dp.include_router(lookup.router)
    dp.include_router(history.router)
    dp.include_router(profile.router)
    dp.include_router(admin.router)
    dp.include_router(errors.router)

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        close_client()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logging.info("Shutdown requested")
