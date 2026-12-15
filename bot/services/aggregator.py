import logging

from bot.config import Settings
from bot.services import icmr, truecaller

logger = logging.getLogger(__name__)


def _dedupe_key(rec: dict) -> tuple:
    aadhaar = rec.get("aadhaar")
    if aadhaar and aadhaar != "N/A":
        return ("aadhaar", str(aadhaar))
    return (
        "fallback",
        str(rec.get("name", "")).strip().lower(),
        str(rec.get("phone", "")).strip(),
        str(rec.get("address", "")).strip().lower(),
    )


async def lookup_number(number: str, settings: Settings) -> list[dict]:
    primary = await icmr.search_phone(number, settings)
    results = list(primary)

    if settings.enable_truecaller_fallback:
        fallback = await truecaller.search_phone(number, settings)
        results.extend(fallback)

    seen: set[tuple] = set()
    unique: list[dict] = []
    for rec in results:
        key = _dedupe_key(rec)
        if key in seen:
            continue
        seen.add(key)
        unique.append(rec)

    logger.info("Aggregated %d records for %s", len(unique), number)
    return unique
