from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class OSINTRecord:
    name: str = "N/A"
    address: str = "N/A"
    phone: str = "N/A"
    father: str = "N/A"
    circle: str = "N/A"
    aadhaar: str = "N/A"
    alt_phone: str = "N/A"
    source: str = "unknown"


@dataclass
class LookupEntry:
    user_id: int
    query: str
    normalized: str
    records: list[dict] = field(default_factory=list)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
