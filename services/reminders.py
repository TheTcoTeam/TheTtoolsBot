"""Natural-language reminder duration parser."""

import re

UNIT_SECONDS = {
    "s": 1, "sec": 1, "secs": 1, "second": 1, "seconds": 1,
    "m": 60, "min": 60, "mins": 60, "minute": 60, "minutes": 60,
    "h": 3600, "hr": 3600, "hrs": 3600, "hour": 3600, "hours": 3600,
    "d": 86400, "day": 86400, "days": 86400,
    "w": 604800, "wk": 604800, "week": 604800, "weeks": 604800,
}


def parse_reminder(raw: str) -> tuple[int, str]:
    """Parse strings like '30m check oven', 'in 2 hours call mom', or '1h30m meeting'."""
    text = raw.strip()
    if text.lower().startswith("in "):
        text = text[3:].strip()

    # Match one or more leading duration tokens like '1h 30m' or '45m'
    pattern = re.compile(
        r"^(?:(\d+)\s*(weeks?|wks?|w|days?|d|hours?|hrs?|h|minutes?|mins?|m|seconds?|secs?|s)(?=\s|,|$|\d)[\s,]*)+",
        re.I,
    )
    m = pattern.match(text)
    if not m:
        raise ValueError("Start with a time like `15m`, `2h`, or `1d` (e.g. `30m check oven`).")

    prefix = m.group(0)
    note = text[len(prefix):].strip()
    if note.lower().startswith("to "):
        note = note[3:].strip()
    if not note:
        raise ValueError("Include a reminder message after the time (e.g. `30m check oven`).")

    total_seconds = 0
    for num_str, unit in re.findall(r"(\d+)\s*([a-zA-Z]+)", prefix):
        mult = UNIT_SECONDS.get(unit.lower())
        if mult:
            total_seconds += int(num_str) * mult

    if total_seconds < 5:
        raise ValueError("Reminder delay must be at least 5 seconds.")
    if total_seconds > 365 * 86400:
        raise ValueError("Reminder delay cannot exceed 1 year.")

    return total_seconds, note


def format_duration(seconds: int) -> str:
    if seconds < 60:
        return f"{seconds}s"
    if seconds < 3600:
        return f"{seconds // 60}m"
    if seconds < 86400:
        hrs, rem = divmod(seconds, 3600)
        mins = rem // 60
        return f"{hrs}h {mins}m" if mins else f"{hrs}h"
    days, rem = divmod(seconds, 86400)
    hrs = rem // 3600
    return f"{days}d {hrs}h" if hrs else f"{days}d"
