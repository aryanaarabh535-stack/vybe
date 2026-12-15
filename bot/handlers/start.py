from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from bot.callbacks.factory import MenuCB
from bot.config import get_settings
from bot.keyboards.inline import back_to_menu, main_menu

router = Router(name="start")

WELCOME = (
    "🛰️ <b>OSINT Console</b>\n\n"
    "Send a <b>10-digit Indian mobile number</b> and I will aggregate public records.\n\n"
    "🔍 <b>Lookup</b> — run a number\n"
    "📜 <b>History</b> — your last queries\n"
    "👤 <b>Profile</b> — credits &amp; usage\n"
    "ℹ️ <b>Help</b> — how it works\n\n"
    "<i>Tap a button below.</i>"
)

HELP = (
    "ℹ️ <b>How it works</b>\n\n"
    "1. Tap <b>🔍 Lookup Number</b>\n"
    "2. Send a 10-digit mobile number starting with 6–9\n"
    "3. I query the OSINT aggregator and format the result\n\n"
    "📡 <b>Sources</b>\n"
    "• Icmr-and-hitek (primary)\n"
    "• Truecaller (fallback, if enabled)\n\n"
    "⚠️ <i>Use only numbers you are authorised to investigate.</i>"
)


@router.message(CommandStart())
async def cmd_start(message: Message, db_user: dict, repo, state: FSMContext) -> None:
    await state.clear()
    is_admin = get_settings().is_admin(message.from_user.id)
    await message.answer(WELCOME, reply_markup=main_menu(is_admin=is_admin))


@router.callback_query(MenuCB.filter(F.action == "home"))
async def cb_home(callback: CallbackQuery, db_user: dict, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    is_admin = get_settings().is_admin(callback.from_user.id)
    try:
        await callback.message.edit_text(
            WELCOME, reply_markup=main_menu(is_admin=is_admin)
        )
    except Exception:
        await callback.message.answer(
            WELCOME, reply_markup=main_menu(is_admin=is_admin)
        )


@router.callback_query(MenuCB.filter(F.action == "help"))
async def cb_help(callback: CallbackQuery) -> None:
    await callback.answer()
    try:
        await callback.message.edit_text(HELP, reply_markup=back_to_menu())
    except Exception:
        await callback.message.answer(HELP, reply_markup=back_to_menu())