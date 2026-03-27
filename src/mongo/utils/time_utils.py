from datetime import datetime, timezone


def utc_now() -> datetime:
    """
    Return a timezone-aware UTC timestamp for MongoDB date fields.
    """
    return datetime.now(timezone.utc)


def resolve_created_at(created_at: datetime | str | None = None) -> datetime:
    """
    Resolve a custom timestamp or fallback to current UTC time.
    Accepts datetime or ISO-8601 string.
    """
    if created_at is None:
        return utc_now()

    if isinstance(created_at, datetime):
        return created_at if created_at.tzinfo else created_at.replace(tzinfo=timezone.utc)

    if isinstance(created_at, str):
        parsed = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)

    raise TypeError("created_at must be None, datetime, or ISO-8601 string")

