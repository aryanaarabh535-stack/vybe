from datetime import datetime, timezone
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument


class Repository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.db = db
        self.users = db["users"]
        self.lookups = db["lookups"]

    async def ensure_indexes(self) -> None:
        await self.users.create_index("user_id", unique=True)
        await self.lookups.create_index([("user_id", 1), ("created_at", -1)])
        await self.lookups.create_index("query")

    async def upsert_user(
        self, user_id: int, username: str | None, full_name: str
    ) -> dict[str, Any]:
        return await self.users.find_one_and_update(
            {"user_id": user_id},
            {
                "$setOnInsert": {
                    "user_id": user_id,
                    "credits": self._default_credits,
                    "is_admin": False,
                    "created_at": datetime.now(timezone.utc),
                },
                "$set": {
                    "username": username or "",
                    "full_name": full_name or "",
                    "last_seen": datetime.now(timezone.utc),
                },
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )

    _default_credits: int = -1

    def set_default_credits(self, credits: int) -> None:
        self._default_credits = credits

    async def get_user(self, user_id: int) -> dict[str, Any] | None:
        return await self.users.find_one({"user_id": user_id})

    async def set_credits(self, user_id: int, credits: int) -> dict[str, Any] | None:
        return await self.users.find_one_and_update(
            {"user_id": user_id},
            {"$set": {"credits": credits}},
            return_document=ReturnDocument.AFTER,
        )

    async def deduct_credit(self, user_id: int, cost: int) -> bool:
        doc = await self.users.find_one({"user_id": user_id})
        if doc is None:
            return False
        credits = doc.get("credits", -1)
        if credits == -1:
            return True
        if credits < cost:
            return False
        await self.users.update_one(
            {"user_id": user_id, "credits": {"$gte": cost}},
            {"$inc": {"credits": -cost}},
        )
        return True

    async def add_lookup(
        self, user_id: int, query: str, normalized: str, records: list[dict]
    ) -> None:
        await self.lookups.insert_one(
            {
                "user_id": user_id,
                "query": query,
                "normalized": normalized,
                "records": records,
                "created_at": datetime.now(timezone.utc),
            }
        )

    async def get_history(
        self, user_id: int, page: int = 0, limit: int = 5
    ) -> tuple[list[dict], int]:
        skip = page * limit
        cursor = (
            self.lookups.find({"user_id": user_id})
            .sort("created_at", -1)
            .skip(skip)
            .limit(limit)
        )
        items = [doc async for doc in cursor]
        total = await self.lookups.count_documents({"user_id": user_id})
        return items, total

    async def stats(self) -> dict[str, int]:
        return {
            "users": await self.users.count_documents({}),
            "lookups": await self.lookups.count_documents({}),
        }

    async def all_user_ids(self) -> list[int]:
        cursor = self.users.find({}, {"user_id": 1})
        return [doc["user_id"] async for doc in cursor]
