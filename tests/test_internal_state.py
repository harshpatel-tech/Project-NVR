
import unittest

from inhabitants.internal_state import InternalState
from inhabitants.inhabitant import Inhabitant


class TestInternalState(unittest.TestCase):

    def setUp(self):
        self.inhabitant = Inhabitant("A", 2, 3)

        self.inhabitant.hunger = 20
        self.inhabitant.thirst = 15
        self.inhabitant.food = 2

    def test_capture_inhabitant_state(self):
        state = InternalState.from_inhabitant(
            self.inhabitant
        )

        self.assertEqual(state.hunger, 20)
        self.assertEqual(state.thirst, 15)
        self.assertEqual(state.food, 2)
        self.assertTrue(state.alive)

    def test_capture_death_information(self):
        self.inhabitant.alive = False
        self.inhabitant.death_turn = 50
        self.inhabitant.death_cause = "thirst"

        state = InternalState.from_inhabitant(
            self.inhabitant
        )

        self.assertFalse(state.alive)
        self.assertEqual(state.death_turn, 50)
        self.assertEqual(state.death_cause, "thirst")

    def test_apply_state_to_another_inhabitant(self):
        state = InternalState(
            hunger=30,
            thirst=25,
            food=1,
            alive=True
        )

        target = Inhabitant("B", 8, 8)
        state.apply_to(target)

        self.assertEqual(target.hunger, 30)
        self.assertEqual(target.thirst, 25)
        self.assertEqual(target.food, 1)
        self.assertTrue(target.alive)

    def test_apply_death_information(self):
        state = InternalState(
            hunger=60,
            thirst=60,
            food=0,
            alive=False,
            death_turn=40,
            death_cause="hunger"
        )

        state.apply_to(self.inhabitant)

        self.assertFalse(self.inhabitant.alive)
        self.assertEqual(self.inhabitant.death_turn, 40)
        self.assertEqual(self.inhabitant.death_cause, "hunger")

    def test_dictionary_serialization(self):
        state = InternalState(
            hunger=20,
            thirst=15,
            food=2
        )

        restored = InternalState.from_dict(
            state.to_dict()
        )

        self.assertEqual(restored, state)

    def test_copy_creates_independent_state(self):
        original = InternalState(
            hunger=20,
            thirst=15,
            food=2
        )

        copied = original.copy()
        copied.hunger = 40

        self.assertEqual(original.hunger, 20)
        self.assertEqual(copied.hunger, 40)

    def test_rejects_non_dictionary_data(self):
        with self.assertRaises(TypeError):
            InternalState.from_dict("invalid")

    def test_rejects_incomplete_data(self):
        with self.assertRaises(ValueError):
            InternalState.from_dict({
                "hunger": 20,
                "thirst": 15
            })

    def test_does_not_change_source_inhabitant(self):
        original = (
            self.inhabitant.hunger,
            self.inhabitant.thirst,
            self.inhabitant.food
        )

        InternalState.from_inhabitant(
            self.inhabitant
        )

        updated = (
            self.inhabitant.hunger,
            self.inhabitant.thirst,
            self.inhabitant.food
        )

        self.assertEqual(original, updated)


if __name__ == "__main__":
    unittest.main()
