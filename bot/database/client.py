from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

_client: AsyncIOMotorClient | None = None


def init_client(uri: str) -> None:
    """Call AFTER the event loop is running (inside async main)."""
    global _client
    _client = AsyncIOMotorClient(
        uri,
        maxPoolSize=50,
        minPoolSize=5,
        serverSelectionTimeoutMS=5000,
        retryWrites=True,
    )


def get_client() -> AsyncIOMotorClient:
    if _client is None:
        raise RuntimeError("Mongo client not initialized. Call init_client() first.")
    return _client


def get_db(name: str) -> AsyncIOMotorDatabase:
    return get_client()[name]


def close_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
