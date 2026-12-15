import logging
from typing import Any

import httpx

from bot.config import Settings

logger = logging.getLogger(__name__)


def _extract_results(payload: Any) -> list[dict]:
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        for key in ("results", "data", "records", "result"):
            value = payload.get(key)
            if isinstance(value, list):
                return [x for x in value if isinstance(x, dict)]
    return []


async def search_phone(number: str, settings: Settings) -> list[dict]:
    url = settings.icmr_base_url.rstrip("/") + "/search"
    params = {
        "field": "phoneNumber",
        "q": number.lstrip("+"),
        "limit": settings.icmr_limit,
    }
    try:
        async with httpx.AsyncClient(timeout=settings.icmr_timeout) as client:
            resp = await client.get(url, params=params)
            resp.raise_for_status()
            payload = resp.json()
    except Exception as exc:
        logger.warning("ICMR lookup failed for %s: %s", number, exc)
        return []

    results = _extract_results(payload)
    normalized: list[dict] = []
    for item in results:
        normalized.append(
            {
                "name": item.get("name") or "N/A",
                "father": item.get("fathersName") or item.get("father") or "N/A",
                "phone": item.get("phoneNumber") or number,
                "alt_phone": item.get("otherNumber") or "N/A",
                "address": item.get("address") or "N/A",
                "district": item.get("district") or "",
                "state": item.get("state") or "",
                "pincode": item.get("pincode") or "",
                "circle": item.get("circle") or item.get("operator") or "N/A",
                "aadhaar": item.get("aadharNumber") or item.get("aadhaar") or "N/A",
                "source": "icmr-hitek",
            }
        )
    return normalized
