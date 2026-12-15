from unittest.mock import AsyncMock, MagicMock

import pytest

from bot.handlers.start import cmd_start


@pytest.mark.asyncio
async def test_cmd_start_sends_menu():
    message = AsyncMock()
    message.from_user.id = 42
    state = AsyncMock()
    repo = AsyncMock()
    db_user = {"user_id": 42, "credits": -1, "is_admin": False}

    await cmd_start(message, db_user, repo, state)

    message.answer.assert_awaited_once()
    kwargs = message.answer.call_args.kwargs
    assert "reply_markup" in kwargs
