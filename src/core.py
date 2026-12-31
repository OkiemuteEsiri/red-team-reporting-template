"""Local-only validation helpers. No network, subprocesses or external dependencies."""
from datetime import datetime, timezone


class InputError(ValueError):
    """An invalid or incomplete assessment artifact."""


def require_object(value, keys, label):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise InputError(f"{label}: expected exactly {', '.join(sorted(keys))}")
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip() or len(value) > 400:
        raise InputError(f"{label}: expected nonempty string up to 400 characters")
    if any(ord(c) < 32 or ord(c) == 127 for c in value):
        raise InputError(f"{label}: control characters are not permitted")
    return value.strip()


def choice(value, options, label):
    value = text(value, label)
    if value not in options:
        raise InputError(f"{label}: expected one of {', '.join(sorted(options))}")
    return value


def boolean(value, label):
    if type(value) is not bool:
        raise InputError(f"{label}: expected boolean")
    return value


def rows(value, label):
    if not isinstance(value, list) or not value or len(value) > 10000:
        raise InputError(f"{label}: expected 1–10000 rows")
    return value


def unique(value, seen, label):
    value = text(value, label)
    if value in seen:
        raise InputError(f"{label}: duplicate identifier {value}")
    seen.add(value)
    return value


def timestamp(value, label):
    value = text(value, label)
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise InputError(f"{label}: invalid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or 'T' not in value:
        raise InputError(f"{label}: explicit timezone and time required")
    return parsed.astimezone(timezone.utc)


def positive_int(value, label, maximum=100000):
    if type(value) is not int or not 1 <= value <= maximum:
        raise InputError(f"{label}: expected integer between 1 and {maximum}")
    return value
