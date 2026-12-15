from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.callbacks.factory import LookupCB
from bot.config import Settings
from bot.keyboards.inline import back_to_menu, lookup_actions
from bot.services.aggregator import lookup_number
from bot.utils.formatting import esc, format_records
from bot.utils.validators import is_valid_indian_number, normalize_indian_number

router = Router(name="lookup")


class LookupStates(StatesGroup):
    waiting_number = State()


@router.callback_query(LookupCB.filter(F.action == "start"))
async def cb_start_lookup(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.set_state(LookupStates.waiting_number)
    text = (
        "🔍 <b>Send the number</b>\n\n"
        "10 digits, starting with 6, 7, 8 or 9.\n"
        "<i>Example:</i> <code>9876543210</code>\n\n"
        "Tap <b>🏠 Main Menu</b> to cancel."
    )
    try:
        await callback.message.edit_text(text, reply_markup=back_to_menu())
    except Exception:
        await callback.message.answer(text, reply_markup=back_to_menu())


@router.message(LookupStates.waiting_number, F.text)
async def process_number(
    message: Message,
    state: FSMContext,
    repo,
    db_user: dict,
    settings: Settings,
) -> None:
    raw = (message.text or "").strip()

    if not is_valid_indian_number(raw):
        await message.answer(
            "❌ <b>Invalid number.</b>\n"
            "Send exactly 10 digits starting with 6–9.",
            reply_markup=back_to_menu(),
        )
        return

    normalized = normalize_indian_number(raw)
    await state.clear()

    credits = int(db_user.get("credits", settings.default_credits))
    is_unlimited = credits == -1
    if not is_unlimited and credits < settings.lookup_cost:
        await message.answer(
            "🚫 <b>No credits left.</b>\n"
            "Contact an admin to top up.",
            reply_markup=back_to_menu(),
        )
        return

    status = await message.answer(
        f"🔎 <b>Querying</b> <code>{esc(normalized)}</code> ...\n"
        "<i>This may take a few seconds.</i>"
    )

    try:
        records = await lookup_number(normalized, settings)
    except Exception:
        await status.edit_text(
            "⚠️ <b>Upstream error.</b>\n"
            "The OSINT source did not respond. Try again shortly.",
            reply_markup=lookup_actions(),
        )
        return

    if not records:
        await status.edit_text(
            format_records([], normalized),
            reply_markup=lookup_actions(),
        )
        return

    if not is_unlimited:
        ok = await repo.deduct_credit(message.from_user.id, settings.lookup_cost)
        if not ok:
            await status.edit_text(
                "🚫 <b>No credits left.</b>",
                reply_markup=back_to_menu(),
            )
            return

    await repo.add_lookup(message.from_user.id, raw, normalized, records)

    text = format_records(records, normalized)
    if len(text) > 3900:
        text = text[:3900] + "\n\n<i>… output truncated</i>"

    await status.edit_text(text, reply_markup=lookup_actions())
