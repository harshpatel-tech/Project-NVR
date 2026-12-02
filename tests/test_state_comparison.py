import unittest

from inhabitants.inhabitant import Inhabitant
from inhabitants.state_comparison import StateComparisonSystem


class TestStateComparisonSystem(unittest.TestCase):

    def setUp(self):
        self.a = Inhabitant("A", 0, 0)
        self.b = Inhabitant("B", 5, 5)

        self.comparison = StateComparisonSystem()

    def test_identical_states(self):
        result = self.comparison.compare(self.a, self.b)

        self.assertTrue(result["identical"])
        self.assertEqual(result["differences"], {})

    def test_detects_hunger_difference(self):
        self.a.hunger = 20

        result = self.comparison.compare(self.a, self.b)

        self.assertFalse(result["identical"])
        self.assertEqual(
            result["differences"]["hunger"],
            {
                "inhabitant_a": 20,
                "inhabitant_b": 0
            }
        )

    def test_detects_thirst_difference(self):
        self.a.thirst = 15

        result = self.comparison.compare(self.a, self.b)

        self.assertIn("thirst", result["differences"])

    def test_detects_food_difference(self):
        self.a.food = 10

        result = self.comparison.compare(self.a, self.b)

        self.assertIn("food", result["differences"])

    def test_detects_alive_difference(self):
        self.a.alive = False

        result = self.comparison.compare(self.a, self.b)

        self.assertIn("alive", result["differences"])

    def test_detects_death_information_difference(self):
        self.a.alive = False
        self.a.death_turn = 25
        self.a.death_cause = "hunger"

        result = self.comparison.compare(self.a, self.b)

        self.assertIn("death_turn", result["differences"])
        self.assertIn("death_cause", result["differences"])

    def test_multiple_differences(self):
        self.a.hunger = 20
        self.a.thirst = 15
        self.a.food = 5

        result = self.comparison.compare(self.a, self.b)

        self.assertEqual(
            set(result["differences"].keys()),
            {"hunger", "thirst", "food"}
        )

    def test_returns_both_states(self):
        result = self.comparison.compare(self.a, self.b)

        self.assertIn("state_a", result)
        self.assertIn("state_b", result)

    def test_comparison_does_not_modify_inhabitants(self):
        self.a.hunger = 20
        self.b.food = 10

        original_a = self.a.hunger
        original_b = self.b.food

        self.comparison.compare(self.a, self.b)

        self.assertEqual(self.a.hunger, original_a)
        self.assertEqual(self.b.food, original_b)

    def test_cannot_compare_inhabitant_with_itself(self):
        with self.assertRaises(ValueError):
            self.comparison.compare(self.a, self.a)


if __name__ == "__main__":
    unittest.main()