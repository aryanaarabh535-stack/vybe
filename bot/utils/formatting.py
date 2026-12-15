import html
from datetime import datetime, timezone

_SMALLCAPS = {
    "a": "ᴀ", "b": "ʙ", "c": "ᴄ", "d": "ᴅ", "e": "ᴇ", "f": "ғ",
    "g": "ɢ", "h": "ʜ", "i": "ɪ", "j": "ᴊ", "k": "ᴋ", "l": "ʟ",
    "m": "ᴍ", "n": "ɴ", "o": "ᴏ", "p": "ᴘ", "q": "ǫ", "r": "ʀ",
    "s": "s", "t": "ᴛ", "u": "ᴜ", "v": "ᴠ", "w": "ᴡ", "x": "x",
    "y": "ʏ", "z": "ᴢ",
}


def smcaps(text: str) -> str:
    return "".join(_SMALLCAPS.get(ch.lower(), ch) for ch in text)


def esc(value: object) -> str:
    return html.escape(str(value if value not in (None, "") else "N/A"))


def _addr(rec: dict) -> str:
    parts = [
        rec.get("address"),
        rec.get("district"),
        rec.get("state"),
        rec.get("pincode"),
    ]
    clean = [str(p).strip() for p in parts if p and str(p).strip()]
    return "!".join(clean) if clean else "N/A"


def format_records(records: list[dict], query: str) -> str:
    if not records:
        return (
            f"🔎 <b>{smcaps('summary')}: 0 {smcaps('record(s)')} {smcaps('found')}.</b>\n\n"
            f"<i>No records for</i> <code>{esc(query)}</code>.\n"
            f"<i>Try another number or check the source status.</i>"
        )

    lines = [
        f"🔎 <b>{smcaps('summary')}: {len(records)} {smcaps('record(s)')} {smcaps('found')}.</b>\n",
        "— — — — — — — — — — — —\n",
    ]

    for i, rec in enumerate(records, 1):
        lines.append(f"<b>[ {smcaps('record')} {i} ]</b>")
        lines.append(f"👤 <b>{smcaps('name')}:</b> {esc(rec.get('name'))}")
        lines.append(f"🏠 <b>{smcaps('address')}:</b> {esc(_addr(rec))}")
        lines.append(f"📱 <b>{smcaps('mobile')}:</b> <code>{esc(rec.get('phone'))}</code>")
        lines.append(f"👴 <b>{smcaps('father')}:</b> {esc(rec.get('father'))}")
        lines.append(f"🔵 <b>{smcaps('circle')}:</b> {esc(rec.get('circle'))}")
        lines.append(f"🪪 <b>{smcaps('aadhaar')}:</b> <code>{esc(rec.get('aadhaar'))}</code>")
        if rec.get("alt_phone") and rec.get("alt_phone") != "N/A":
            lines.append(f"📱 <b>{smcaps('alt')}:</b> <code>{esc(rec.get('alt_phone'))}</code>")
        lines.append(f"<i>{smcaps('source')}: {esc(rec.get('source'))}</i>")
        lines.append("— — — — — — — — — — — —\n")

    now = datetime.now(timezone.utc).strftime("%d-%b-%Y %I:%M %p")
    lines.append(f"📅 <b>{smcaps('generated')}:</b> {now}")
    lines.append("🛡️ <i>Powered by your OSINT stack</i>")
    lines.append("")
    lines.append("— — — — — — — — — — — —")
    lines.append(f"<b>{smcaps('tries remaining')}:</b> unlimited")
    return "\n".join(lines)


def format_history_item(doc: dict) -> str:
    created = doc.get("created_at")
    ts = created.strftime("%d-%b-%Y %I:%M %p") if created else "N/A"
    count = len(doc.get("records", []))
    return (
        f"🔹 <code>{esc(doc.get('normalized'))}</code>\n"
        f"   <i>{count} record(s) · {ts}</i>"
    )
