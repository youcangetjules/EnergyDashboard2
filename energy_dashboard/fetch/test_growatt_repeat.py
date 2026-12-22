"""A repeated Growatt cloud answer is not a new reading (BUG-093)."""
from __future__ import annotations

import unittest
from datetime import datetime, timedelta

from energy_dashboard.fetch.growatt_repeat import (
    REPEAT_HOLD_S,
    RepeatWatch,
    live_fingerprint,
)

# The answer the cloud gave from 02:54 on 10 December 2026 until Grott was
# restarted on 22 December. SOC and the powers are the stored row
# (growatt_readings: 10 %, PV 0.0003 kW, import 0.608 kW, load 0.6083 kW).
# The volts and frequency were not stored; these are stand-in values.
FROZEN = {
    "SOC": "10",
    "chargePower": 0.0,
    "pdisCharge1": 0.0,
    "ppv": 0.0003,
    "pactouser": 0.608,
    "pactogrid": 0.0,
    "pLocalLoad": 0.6083,
    "vPv1": "21.6",
    "vPv2": "13.8",
    "vBat": "51.7",
    "vAc1": "240.5",
    "fAc": "49.95",
}

START = datetime(2026, 12, 10, 2, 54, 58)


def _live(minute: int) -> dict:
    """A house that is being measured: load, volts, and frequency move."""
    out = dict(FROZEN)
    out["pLocalLoad"] = 0.55 + 0.003 * minute
    out["pactouser"] = out["pLocalLoad"] - 0.0003
    out["vAc1"] = f"{239.0 + (minute % 7) * 0.3:.1f}"
    out["fAc"] = f"{49.95 + (minute % 5) * 0.01:.2f}"
    return out


class RepeatWatchTests(unittest.TestCase):
    def test_changing_answers_are_never_a_repeat(self):
        watch = RepeatWatch()
        for minute in range(0, 24 * 60, 5):
            state = watch.note(_live(minute), now=START + timedelta(minutes=minute))
            self.assertFalse(state.repeated)

    def test_same_answer_trips_after_the_hold(self):
        watch = RepeatWatch()
        tripped_at = None
        for minute in range(0, 61, 5):
            state = watch.note(dict(FROZEN), now=START + timedelta(minutes=minute))
            if state.repeated and tripped_at is None:
                tripped_at = minute
        self.assertEqual(tripped_at, REPEAT_HOLD_S // 60)
        self.assertEqual(state.since, START)
        self.assertEqual(state.reason(), "no new reading since 02:54 on 10 Dec")

    def test_stays_tripped_across_midnight(self):
        watch = RepeatWatch()
        state = None
        for minute in range(0, 3 * 24 * 60, 10):
            state = watch.note(dict(FROZEN), now=START + timedelta(minutes=minute))
        self.assertTrue(state.repeated)
        self.assertEqual(state.since, START)

    def test_two_answers_far_apart_are_not_enough(self):
        # A paused poll: one answer, a long wait, then the same answer once.
        watch = RepeatWatch()
        watch.note(dict(FROZEN), now=START)
        state = watch.note(dict(FROZEN), now=START + timedelta(hours=2))
        self.assertFalse(state.repeated)
        state = watch.note(dict(FROZEN), now=START + timedelta(hours=2, minutes=5))
        self.assertTrue(state.repeated)

    def test_a_short_run_of_the_same_answer_is_not_a_repeat(self):
        # Polling faster than the stick uploads gives the same answer a few times.
        watch = RepeatWatch()
        for second in range(0, 300, 60):
            state = watch.note(dict(FROZEN), now=START + timedelta(seconds=second))
            self.assertFalse(state.repeated)

    def test_a_fresh_reading_clears_it(self):
        watch = RepeatWatch()
        for minute in range(0, 61, 5):
            watch.note(dict(FROZEN), now=START + timedelta(minutes=minute))
        state = watch.note(_live(3), now=START + timedelta(minutes=65))
        self.assertFalse(state.repeated)
        self.assertEqual(state.reason(), "")
        state = watch.note(_live(4), now=START + timedelta(minutes=70))
        self.assertFalse(state.repeated)

    def test_number_format_does_not_hide_a_repeat(self):
        watch = RepeatWatch()
        as_text = {k: str(v) for k, v in FROZEN.items()}
        as_numbers = {k: float(v) for k, v in FROZEN.items()}
        state = None
        for i, minute in enumerate(range(0, 41, 5)):
            answer = as_text if i % 2 else as_numbers
            state = watch.note(answer, now=START + timedelta(minutes=minute))
        self.assertTrue(state.repeated)

    def test_todays_totals_are_not_part_of_it(self):
        # A midnight reset of today's kWh must not restart the clock.
        self.assertEqual(
            live_fingerprint({**FROZEN, "epvToday": 5.5}),
            live_fingerprint({**FROZEN, "epvToday": 0.0}),
        )

    def test_an_answer_with_too_few_figures_is_not_judged(self):
        watch = RepeatWatch()
        thin = {"SOC": 10, "ppv": 0.0}
        self.assertIsNone(live_fingerprint(thin))
        self.assertIsNone(live_fingerprint(None))
        state = None
        for minute in range(0, 121, 5):
            state = watch.note(thin, now=START + timedelta(minutes=minute))
        self.assertFalse(state.repeated)

    def test_an_answer_rounded_to_100_watts_is_not_judged(self):
        # Stored rows, 25 November 2026, 18:23 to 19:08: the older cloud answer
        # gave powers to 0.1 kW, and a steady 1.2 kW evening load read the same
        # for 45 minutes while the house was being measured (it read 1.1 kW
        # just before and 1.3 kW just after). Holding those rows back would
        # throw away real readings.
        coarse = {
            "SOC": "10",
            "chargePower": 0.0,
            "pdisCharge1": 0.0,
            "ppv": 0.0,
            "pactouser": 1.2,
            "pactogrid": 0.0,
            "pLocalLoad": 1.2,
            "vPv1": "121.7",
            "vPv2": "107.8",
        }
        self.assertIsNone(live_fingerprint(coarse))
        watch = RepeatWatch()
        state = None
        for minute in range(0, 181, 1):
            state = watch.note(coarse, now=START + timedelta(minutes=minute))
        self.assertFalse(state.repeated)

    def test_one_power_to_the_watt_is_enough_to_judge(self):
        self.assertIsNotNone(live_fingerprint({**FROZEN, "ppv": 0.0, "pLocalLoad": 0.61}))
        self.assertIsNone(
            live_fingerprint({**FROZEN, "ppv": 0.0, "pactouser": 0.61, "pLocalLoad": 0.61})
        )

    def test_a_clock_that_goes_back_starts_again(self):
        watch = RepeatWatch()
        watch.note(dict(FROZEN), now=START)
        state = watch.note(dict(FROZEN), now=START - timedelta(hours=1))
        self.assertFalse(state.repeated)
        self.assertEqual(state.answers, 1)


if __name__ == "__main__":
    unittest.main()
