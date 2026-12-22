"""Tell a repeated Growatt cloud answer from a fresh reading.

When the inverter's data stick stops reaching Growatt (stick offline, Grott
stopped, broadband down), the cloud goes on answering with the last figures
it was given. Each answer looks like a reading. It is the same reading.

A live house does not hold every instantaneous figure still when the powers
are reported to the watt: load and grid power move between one answer and
the next. So when every figure is identical for ``REPEAT_HOLD_S`` across at
least ``REPEAT_MIN_ANSWERS`` answers, the cloud is repeating itself.

Checked against this house's stored rows (``growatt_readings``, 7 Nov to
22 Dec 2026):

- Open API answers, 29 Nov to 10 Dec (2,862 rows, powers to 0.1 W): the
  longest run of identical figures while live was 11 minutes.
- The 10 to 22 Dec outage: one set of figures for twelve days.
- Older answers rounded to 0.1 kW (25 and 27 Nov): a steady evening or
  night load read the same for 45 to 80 minutes while the house was being
  measured. Those cannot be told from a repeat, so an answer with no power
  figure finer than 10 W is not judged at all. Better to store a possible
  repeat than to throw away a real reading.

Pure logic. No Qt, no network, no database. The dashboard and the collector
both use it, so neither stores the repeat as a new row.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass
from datetime import datetime

REPEAT_HOLD_S = 30 * 60
REPEAT_MIN_ANSWERS = 3

# Too few figures to judge, so say nothing rather than guess.
_MIN_FIGURES = 4

# Instantaneous figures from the live status (legacy mix_system_status names,
# which the Open API V1 mapping also fills). Today's totals are left out so a
# midnight reset cannot restart the clock.
_FIGURE_KEYS = (
    "SOC",
    "chargePower",
    "pdisCharge1",
    "ppv",
    "pPv1",
    "pPv2",
    "pactouser",
    "pactogrid",
    "pLocalLoad",
    "vPv1",
    "vPv2",
    "vBat",
    "vAc1",
    "fAc",
)

# Powers, in kW. At least one must be finer than 10 W for the answer to be
# judged (see the module notes on answers rounded to 0.1 kW).
_POWER_KEYS = frozenset({
    "chargePower",
    "pdisCharge1",
    "ppv",
    "pPv1",
    "pPv2",
    "pactouser",
    "pactogrid",
    "pLocalLoad",
})

_BLANK = {"", "--", "none", "null"}


def _finer_than_10w(kw) -> bool:
    """True when a kW figure does not sit on a 10 W step."""
    if not isinstance(kw, float):
        return False
    steps = kw * 100.0
    return abs(steps - round(steps)) > 1e-6


def _figure(value):
    """One figure in a comparable form, or None when it is blank."""
    if value is None or isinstance(value, bool):
        return None
    text = str(value).strip()
    if text.lower() in _BLANK:
        return None
    try:
        return round(float(text), 6)
    except (TypeError, ValueError):
        return text


def live_fingerprint(status) -> tuple | None:
    """The instantaneous figures of one cloud answer.

    None when the answer cannot be judged: too few figures, or powers so
    coarsely rounded that a live house could hold them all still.
    """
    if not isinstance(status, dict):
        return None
    figures = []
    fine = False
    for key in _FIGURE_KEYS:
        val = _figure(status.get(key))
        if val is None:
            continue
        figures.append((key, val))
        if key in _POWER_KEYS and _finer_than_10w(val):
            fine = True
    if len(figures) < _MIN_FIGURES or not fine:
        return None
    return tuple(figures)


@dataclass(frozen=True)
class RepeatState:
    """What the watch makes of the latest cloud answer."""

    repeated: bool
    since: datetime | None
    answers: int

    def reason(self) -> str:
        """Plain words for the status line and the alarm. Empty when fresh.

        ``since`` is when this program first got the reading it is still
        being given, which is all it can vouch for. After a restart in the
        middle of an outage that is the restart, not the start of the outage.
        """
        if not self.repeated or self.since is None:
            return ""
        return (
            f"no new reading since {self.since:%H:%M} "
            f"on {self.since.day} {self.since:%b}"
        )


_FRESH = RepeatState(False, None, 0)


class RepeatWatch:
    """Remembers the last cloud answer and how long it has been the same."""

    def __init__(
        self,
        hold_s: float = REPEAT_HOLD_S,
        min_answers: int = REPEAT_MIN_ANSWERS,
    ):
        self.hold_s = float(hold_s)
        self.min_answers = max(2, int(min_answers))
        self._lock = threading.Lock()
        self._fingerprint = None
        self._since = None
        self._answers = 0

    def reset(self) -> None:
        with self._lock:
            self._fingerprint = None
            self._since = None
            self._answers = 0

    def note(self, status, *, now: datetime | None = None) -> RepeatState:
        """Record one cloud answer. Returns whether it is a repeat yet."""
        now = now or datetime.now()
        fp = live_fingerprint(status)
        with self._lock:
            if fp is None:
                # Cannot judge this answer. Do not call it a repeat, and do
                # not let it count towards one.
                self._fingerprint = None
                self._since = None
                self._answers = 0
                return _FRESH
            if fp != self._fingerprint or self._since is None or now < self._since:
                self._fingerprint = fp
                self._since = now
                self._answers = 1
                return RepeatState(False, now, 1)
            self._answers += 1
            held_s = (now - self._since).total_seconds()
            repeated = held_s >= self.hold_s and self._answers >= self.min_answers
            return RepeatState(repeated, self._since, self._answers)


__all__ = [
    "REPEAT_HOLD_S",
    "REPEAT_MIN_ANSWERS",
    "RepeatState",
    "RepeatWatch",
    "live_fingerprint",
]
