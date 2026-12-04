"""Shift all RhythmicaLyrics time tags by a signed number of 10 ms units."""
from __future__ import annotations

import re

# Also recognizes extended [1|03:46:34] tags used inside ruby annotations.
# The prefix and time tag width are preserved.
_TIME_TAG = re.compile(
    r"\[(?:(?P<prefix>\d+)\|)?(?P<minute>\d{2,}):"
    r"(?P<second>\d{2}):(?P<centisecond>\d{2})\]"
)


def shift_time_tags(text: str, offset_centiseconds: int) -> tuple[str, int]:
    """Return (shifted text, tag count). Does not alter text on failure.

    One unit is 10 ms (1/100 s). Reject shifts that would place any
    individual tag before 00:00:00, instead of silently clamping it.
    """
    offset_centiseconds = int(offset_centiseconds)
    count = 0

    def replace(match: re.Match[str]) -> str:
        nonlocal count
        minute = int(match.group("minute"))
        second = int(match.group("second"))
        centisecond = int(match.group("centisecond"))
        if second >= 60 or centisecond >= 100:
            return match.group(0)

        value = (minute * 60 + second) * 100 + centisecond
        shifted = value + offset_centiseconds
        if shifted < 0:
            raise ValueError(
                f"{match.group(0)} を {offset_centiseconds:+d}（10ms単位）"
                "ずらすと、時刻が0より前になります。"
            )

        new_minute, rest = divmod(shifted, 6000)
        new_second, new_centisecond = divmod(rest, 100)
        width = max(2, len(match.group("minute")))
        prefix = match.group("prefix")
        head = f"{prefix}|" if prefix is not None else ""
        count += 1
        return f"[{head}{new_minute:0{width}d}:{new_second:02d}:{new_centisecond:02d}]"

    return _TIME_TAG.sub(replace, text), count
