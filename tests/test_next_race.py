import os
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent.tools import get_upcoming_race, select_next_race


def _race(round_, date, time="13:00:00Z"):
    race = {
        "round": str(round_),
        "raceName": f"Race {round_}",
        "date": date,
        "Circuit": {"circuitId": f"c{round_}", "circuitName": f"Circuit {round_}"},
    }
    if time:
        race["time"] = time
    return race


def _utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


SCHEDULE = {"season": "2026", "Races": [_race(1, "2026-03-08"), _race(2, "2026-03-15")]}


class SelectNextRaceTest(unittest.TestCase):
    def test_picks_next_future_race(self):
        self.assertEqual(select_next_race(SCHEDULE, _utc(2026, 3, 10))["race_name"], "Race 2")

    def test_race_stays_upcoming_until_it_starts(self):
        self.assertEqual(select_next_race(SCHEDULE, _utc(2026, 3, 8, 12, 59))["round"], "1")
        self.assertEqual(select_next_race(SCHEDULE, _utc(2026, 3, 8, 13, 0))["round"], "2")

    def test_race_without_start_time_lasts_its_whole_date(self):
        schedule = {"season": "2026", "Races": [_race(1, "2026-03-08", time=None)]}
        self.assertEqual(select_next_race(schedule, _utc(2026, 3, 8, 20))["status"], "upcoming")
        self.assertEqual(select_next_race(schedule, _utc(2026, 3, 9))["status"], "season_completed")

    def test_season_completed(self):
        result = select_next_race(SCHEDULE, _utc(2026, 12, 25))
        self.assertEqual(result, {"status": "season_completed", "message": "2026 Season Completed"})

    def test_new_season_without_calendar(self):
        result = select_next_race({"season": "2027", "Races": []}, _utc(2027, 1, 2))
        self.assertEqual(result["message"], "2026 Season Completed")

    def test_request_failure_is_unavailable_not_a_race(self):
        def fail():
            raise ConnectionError("offline")

        result = get_upcoming_race(fail)
        self.assertEqual(result["status"], "unavailable")
        self.assertNotIn("race_name", result)


if __name__ == "__main__":
    unittest.main()
