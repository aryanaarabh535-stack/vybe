import logging
from typing import Any

from bot.config import Settings

logger = logging.getLogger(__name__)


async def search_phone(number: str, settings: Settings) -> list[dict]:
    if not settings.enable_truecaller_fallback or not settings.truecaller_installation_id:
        return []
    try:
        from truecallerpy import search_phonenumber
    except Exception as exc:
        logger.info("truecallerpy unavailable: %s", exc)
        return []

    try:
        response: Any = await search_phonenumber(
            number, "IN", settings.truecaller_installation_id
        )
    except Exception as exc:
        logger.warning("Truecaller lookup failed for %s: %s", number, exc)
        return []

    data = response.get("data", []) if isinstance(response, dict) else []
    out: list[dict] = []
    for item in data:
        addresses = item.get("addresses") or []
        addr = addresses[0].get("address") if addresses else "N/A"
        out.append(
            {
                "name": item.get("name") or "N/A",
                "father": "N/A",
                "phone": item.get("phoneNumber") or number,
                "alt_phone": "N/A",
                "address": addr or "N/A",
                "district": "",
                "state": "",
                "pincode": "",
                "circle": item.get("carrier") or "N/A",
                "aadhaar": "N/A",
                "source": "truecaller",
            }
        )
    return out
