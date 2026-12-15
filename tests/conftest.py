import os

import pytest

os.environ.setdefault("BOT_TOKEN", "42:TEST")
os.environ.setdefault("MONGO_URI", "mongodb://localhost:27017")


@pytest.fixture
def settings():
    from bot.config import Settings

    return Settings(
        bot_token="42:TEST",
        mongo_uri="mongodb://localhost:27017",
        admin_ids="1",
    )
