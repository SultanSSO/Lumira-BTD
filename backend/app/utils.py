from datetime import datetime, timezone


def iso_utc(value: datetime | None) -> str | None:
    """Serialize a naive SQLite datetime as an explicit UTC timestamp."""
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat().replace("+00:00", "Z")
