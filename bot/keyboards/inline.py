from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.callbacks.factory import AdminCB, HistoryCB, LookupCB, MenuCB


def main_menu(is_admin: bool = False) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🔍 Lookup Number", callback_data=LookupCB(action="start").pack())
    kb.button(text="📜 History", callback_data=MenuCB(action="history").pack())
    kb.button(text="👤 Profile", callback_data=MenuCB(action="profile").pack())
    kb.button(text="ℹ️ Help", callback_data=MenuCB(action="help").pack())
    if is_admin:
        kb.button(text="🛡️ Admin Panel", callback_data=MenuCB(action="admin").pack())
    kb.adjust(2, 2, 1)
    return kb.as_markup()


def back_to_menu() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🏠 Main Menu", callback_data=MenuCB(action="home").pack())
    return kb.as_markup()


def lookup_actions() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🔁 New Lookup", callback_data=LookupCB(action="start").pack())
    kb.button(text="🏠 Main Menu", callback_data=MenuCB(action="home").pack())
    kb.adjust(1, 1)
    return kb.as_markup()


def history_nav(page: int, has_next: bool) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    if page > 0:
        kb.button(text="⬅️ Prev", callback_data=HistoryCB(page=page - 1).pack())
    kb.button(text=f"📄 {page + 1}", callback_data=HistoryCB(page=page).pack())
    if has_next:
        kb.button(text="Next ➡️", callback_data=HistoryCB(page=page + 1).pack())
    kb.button(text="🏠 Main Menu", callback_data=MenuCB(action="home").pack())
    kb.adjust(3, 1)
    return kb.as_markup()


def admin_menu() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="📊 Stats", callback_data=AdminCB(action="stats").pack())
    kb.button(text="👥 Users", callback_data=AdminCB(action="users").pack())
    kb.button(text="🏠 Main Menu", callback_data=MenuCB(action="home").pack())
    kb.adjust(2, 1)
    return kb.as_markup()
