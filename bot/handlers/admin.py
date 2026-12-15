from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from bot.callbacks.factory import AdminCB, MenuCB
from bot.filters.admin import IsAdmin
from bot.keyboards.inline import admin_menu
from bot.utils.formatting import esc

router = Router(name="admin")
router.message.filter(IsAdmin())
router.callback_query.filter(IsAdmin())


@router.message(Command("admin"))
async def cmd_admin(message: Message) -> None:
    text = (
        "🛡️ <b>Admin Panel</b>\n\n"
        "Use the buttons below.\n"
        "<i>Commands:</i>\n"
        "<code>/grant &lt;user_id&gt; &lt;credits|-1&gt;</code>\n"
        "<code>/broadcast &lt;text&gt;</code>"
    )
    await message.answer(text, reply_markup=admin_menu())


@router.callback_query(MenuCB.filter(F.action == "admin"))
async def cb_admin_panel(callback: CallbackQuery) -> None:
    await callback.answer()
    text = (
        "🛡️ <b>Admin Panel</b>\n\n"
        "Use the buttons below.\n"
        "<i>Commands:</i>\n"
        "<code>/grant &lt;user_id&gt; &lt;credits|-1&gt;</code>\n"
        "<code>/broadcast &lt;text&gt;</code>"
    )
    try:
        await callback.message.edit_text(text, reply_markup=admin_menu())
    except Exception:
        await callback.message.answer(text, reply_markup=admin_menu())


@router.callback_query(AdminCB.filter(F.action == "stats"))
async def cb_stats(callback: CallbackQuery, repo) -> None:
    await callback.answer()
    stats = await repo.stats()
    text = (
        "📊 <b>Bot Stats</b>\n\n"
        f"👥 Users: <b>{stats['users']}</b>\n"
        f"🔍 Lookups: <b>{stats['lookups']}</b>\n"
    )
    try:
        await callback.message.edit_text(text, reply_markup=admin_menu())
    except Exception:
        await callback.message.answer(text, reply_markup=admin_menu())


@router.callback_query(AdminCB.filter(F.action == "users"))
async def cb_users(callback: CallbackQuery, repo) -> None:
    await callback.answer()
    ids = await repo.all_user_ids()
    preview = "\n".join(f"<code>{uid}</code>" for uid in ids[:20])
    text = (
        f"👥 <b>Users</b> · {len(ids)} total\n\n"
        f"{preview or '<i>none</i>'}\n\n"
        "<i>Showing first 20.</i>"
    )
    try:
        await callback.message.edit_text(text, reply_markup=admin_menu())
    except Exception:
        await callback.message.answer(text, reply_markup=admin_menu())


@router.message(Command("grant"))
async def cmd_grant(message: Message, repo) -> None:
    parts = (message.text or "").split()
    if len(parts) != 3:
        await message.answer(
            "Usage: <code>/grant &lt;user_id&gt; &lt;credits|-1&gt;</code>"
        )
        return
    try:
        target = int(parts[1])
        credits = int(parts[2])
    except ValueError:
        await message.answer("❌ Invalid integers.")
        return
    updated = await repo.set_credits(target, credits)
    if updated is None:
        await message.answer("❌ User not found.")
        return
    await message.answer(
        f"✅ Set credits for <code>{target}</code> to <b>{credits}</b>."
    )


@router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, repo) -> None:
    text = (message.text or "").partition(" ")[2].strip()
    if not text:
        await message.answer("Usage: <code>/broadcast &lt;text&gt;</code>")
        return
    ids = await repo.all_user_ids()
    safe = esc(text)
    sent = 0
    for uid in ids:
        try:
            await message.bot.send_message(
                uid, f"📢 <b>Broadcast</b>\n\n{safe}"
            )
            sent += 1
        except Exception:
            continue
    await message.answer(f"✅ Sent to {sent}/{len(ids)} users.")