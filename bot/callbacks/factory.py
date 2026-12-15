from aiogram.filters.callback_data import CallbackData


class MenuCB(CallbackData, prefix="menu"):
    action: str


class LookupCB(CallbackData, prefix="lookup"):
    action: str


class HistoryCB(CallbackData, prefix="hist"):
    page: int


class AdminCB(CallbackData, prefix="admin"):
    action: str
