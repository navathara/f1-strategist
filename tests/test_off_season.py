import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("GEMINI_API_KEY", "test-key")

from agent import data_agent, strategy_agent


def _data_summary(race):
    with mock.patch.object(data_agent, "get_upcoming_race", return_value=race), \
         mock.patch.object(data_agent, "get_driver_standings", return_value=[]), \
         mock.patch.object(data_agent, "get_circuit_history", return_value={}):
        return data_agent.run_data_agent()


def _system_prompt(race_data):
    with mock.patch.object(strategy_agent.client.models, "generate_content") as generate:
        strategy_agent.run_strategy_agent(race_data, "Build a lineup for the upcoming race.")
    return generate.call_args.kwargs["config"].system_instruction


class OffSeasonPromptTest(unittest.TestCase):
    def test_no_race_instruction_when_there_is_no_upcoming_race(self):
        for status, message in (
            ("season_completed", "2026 Season Completed"),
            ("unavailable", "Race information unavailable"),
        ):
            summary = _data_summary({"status": status, "message": message})
            self.assertIn(strategy_agent.NO_RACE_INSTRUCTION, _system_prompt(summary))

    def test_prompt_unchanged_when_a_race_is_upcoming(self):
        summary = _data_summary({
            "status": "upcoming", "race_name": "Race 1", "circuit_id": "c1",
            "circuit_name": "Circuit 1", "date": "2027-03-07", "round": "1",
        })
        self.assertNotIn(strategy_agent.NO_RACE_INSTRUCTION, _system_prompt(summary))


if __name__ == "__main__":
    unittest.main()
