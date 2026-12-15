import logging

from aiogram import Router
from aiogram.types import ErrorEvent

logger = logging.getLogger(__name__)

router = Router(name="errors")


@router.errors()
async def handle_error(event: ErrorEvent) -> bool:
    logger.exception("Unhandled error: %s", event.exception)
    try:
        update = event.update
        if update.message:
            await update.message.answer(
                "⚠️ <b>Something went wrong.</b>\nThe team has been notified."
            )
        elif update.callback_query:
            await update.callback_query.answer(
                "⚠️ Something went wrong. Try again.", show_alert=True
            )
    except Exception:
        logger.exception("Failed to notify user about error")
    return True
