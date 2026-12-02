
import unittest

from inhabitants.decision import DecisionSystem


class TestDecisionSystem(unittest.TestCase):

    def setUp(self):
        self.decision = DecisionSystem()
        self.state = ("hungry", "thirsty")

    def test_evaluate_available_actions(self):
        q_table = {
            self.state: {
                "eat": 5.0,
                "drink": 3.0,
                "wait": -1.0
            }
        }

        result = self.decision.evaluate_options(
            self.state,
            ["eat", "drink", "wait"],
            q_table
        )

        self.assertEqual(result["best_actions"], ["eat"])
        self.assertEqual(result["best_value"], 5.0)

    def test_identifies_tied_best_actions(self):
        q_table = {
            self.state: {
                "eat": 4.0,
                "drink": 4.0,
                "wait": 1.0
            }
        }

        result = self.decision.evaluate_options(
            self.state,
            ["eat", "drink", "wait"],
            q_table
        )

        self.assertEqual(
            set(result["best_actions"]),
            {"eat", "drink"}
        )

    def test_unseen_actions_receive_zero_value(self):
        result = self.decision.evaluate_options(
            self.state,
            ["eat", "drink"],
            {}
        )

        self.assertEqual(result["best_value"], 0.0)
        self.assertEqual(
            set(result["best_actions"]),
            {"eat", "drink"}
        )

    def test_empty_actions(self):
        result = self.decision.evaluate_options(
            self.state,
            [],
            {}
        )

        self.assertEqual(result["options"], [])
        self.assertIsNone(result["best_value"])
        self.assertEqual(result["best_actions"], [])

    def test_does_not_modify_q_table(self):
        q_table = {
            self.state: {
                "eat": 5.0
            }
        }

        original = {
            self.state: {
                "eat": 5.0
            }
        }

        self.decision.evaluate_options(
            self.state,
            ["eat", "drink"],
            q_table
        )

        self.assertEqual(q_table, original)

    def test_rejects_invalid_actions(self):
        with self.assertRaises(TypeError):
            self.decision.evaluate_options(
                self.state,
                "eat",
                {}
            )

    def test_rejects_non_numeric_q_values(self):
        q_table = {
            self.state: {
                "eat": "high"
            }
        }

        with self.assertRaises(TypeError):
            self.decision.evaluate_options(
                self.state,
                ["eat"],
                q_table
            )


if __name__ == "__main__":
    unittest.main()
