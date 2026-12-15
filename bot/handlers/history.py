from aiogram import F, Router
from aiogram.types import CallbackQuery

from bot.callbacks.factory import HistoryCB, MenuCB
from bot.keyboards.inline import back_to_menu, history_nav
from bot.utils.formatting import format_history_item

router = Router(name="history")

PAGE_SIZE = 5


@router.callback_query(MenuCB.filter(F.action == "history"))
async def cb_history(callback: CallbackQuery, repo) -> None:
    await callback.answer()
    items, total = await repo.get_history(callback.from_user.id, page=0, limit=PAGE_SIZE)
    if not items:
        text = "📜 <b>History is empty.</b>\nRun a lookup first."
        try:
            await callback.message.edit_text(text, reply_markup=back_to_menu())
        except Exception:
            await callback.message.answer(text, reply_markup=back_to_menu())
        return

    lines = [f"📜 <b>History</b> · {total} total\n"]
    for doc in items:
        lines.append(format_history_item(doc))
    text = "\n".join(lines)
    has_next = total > PAGE_SIZE
    try:
        await callback.message.edit_text(
            text, reply_markup=history_nav(0, has_next)
        )
    except Exception:
        await callback.message.answer(text, reply_markup=history_nav(0, has_next))


@router.callback_query(HistoryCB.filter())
async def cb_history_page(
    callback: CallbackQuery, callback_data: HistoryCB, repo
) -> None:
    await callback.answer()
    page = max(callback_data.page, 0)
    items, total = await repo.get_history(
        callback.from_user.id, page=page, limit=PAGE_SIZE
    )
    if not items:
        await callback.answer("No more pages.", show_alert=True)
        return

    lines = [f"📜 <b>History</b> · page {page + 1} · {total} total\n"]
    for doc in items:
        lines.append(format_history_item(doc))
    has_next = (page + 1) * PAGE_SIZE < total
    try:
        await callback.message.edit_text(
            "\n".join(lines), reply_markup=history_nav(page, has_next)
        )
    except Exception:
        pass
