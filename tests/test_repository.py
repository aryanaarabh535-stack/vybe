from unittest.mock import AsyncMock, MagicMock

import pytest

from bot.database.repository import Repository


@pytest.mark.asyncio
async def test_deduct_credit_unlimited():
    db = MagicMock()
    repo = Repository(db)
    repo.users = AsyncMock()
    repo.users.find_one.return_value = {"user_id": 1, "credits": -1}
    assert await repo.deduct_credit(1, 1) is True


@pytest.mark.asyncio
async def test_deduct_credit_insufficient():
    db = MagicMock()
    repo = Repository(db)
    repo.users = AsyncMock()
    repo.users.find_one.return_value = {"user_id": 1, "credits": 0}
    assert await repo.deduct_credit(1, 1) is False


@pytest.mark.asyncio
async def test_deduct_credit_success():
    db = MagicMock()
    repo = Repository(db)
    repo.users = AsyncMock()
    repo.users.find_one.return_value = {"user_id": 1, "credits": 5}
    assert await repo.deduct_credit(1, 1) is True
    repo.users.update_one.assert_awaited_once()
