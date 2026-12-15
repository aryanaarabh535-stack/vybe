from aiogram import F, Router
from aiogram.types import CallbackQuery

from bot.callbacks.factory import MenuCB
from bot.keyboards.inline import back_to_menu
from bot.utils.formatting import esc

router = Router(name="profile")


@router.callback_query(MenuCB.filter(F.action == "profile"))
async def cb_profile(callback: CallbackQuery, db_user: dict, repo) -> None:
    await callback.answer()
    credits = db_user.get("credits", -1)
    credit_line = "♾️ Unlimited" if credits == -1 else f"{credits}"
    stats = await repo.stats()
    text = (
        "👤 <b>Your Profile</b>\n\n"
        f"🆔 <b>ID:</b> <code>{callback.from_user.id}</code>\n"
        f"📛 <b>Name:</b> {esc(callback.from_user.full_name)}\n"
        f"💳 <b>Credits:</b> {credit_line}\n"
        f"📊 <b>Total lookups (bot-wide):</b> {stats['lookups']}\n"
    )
    try:
        await callback.message.edit_text(text, reply_markup=back_to_menu())
    except Exception:
        await callback.message.answer(text, reply_markup=back_to_menu())