import unittest

from inhabitants.inhabitant import Inhabitant
from inhabitants.internal_state import InternalState
from inhabitants.state_transfer import StateTransferSystem


class TestStateTransferSystem(unittest.TestCase):

    def setUp(self):
        self.source = Inhabitant("A", 0, 0)
        self.destination = Inhabitant("B", 5, 5)

        self.transfer_system = StateTransferSystem()

        self.source.hunger = 25
        self.source.thirst = 15
        self.source.food = 8
        self.source.alive = True

    def test_copy_transfers_state(self):
        self.transfer_system.transfer(
            self.source,
            self.destination,
            mode="copy"
        )

        self.assertEqual(self.destination.hunger, 25)
        self.assertEqual(self.destination.thirst, 15)
        self.assertEqual(self.destination.food, 8)

    def test_copy_preserves_source(self):
        self.transfer_system.transfer(
            self.source,
            self.destination,
            mode="copy"
        )

        self.assertEqual(self.source.hunger, 25)
        self.assertEqual(self.source.thirst, 15)
        self.assertEqual(self.source.food, 8)

    def test_move_transfers_state(self):
        self.transfer_system.transfer(
            self.source,
            self.destination,
            mode="move"
        )

        self.assertEqual(self.destination.hunger, 25)
        self.assertEqual(self.destination.thirst, 15)
        self.assertEqual(self.destination.food, 8)

    def test_move_resets_source(self):
        self.transfer_system.transfer(
            self.source,
            self.destination,
            mode="move"
        )

        self.assertEqual(self.source.hunger, 0)
        self.assertEqual(self.source.thirst, 0)
        self.assertEqual(self.source.food, 0)
        self.assertTrue(self.source.alive)
        self.assertIsNone(self.source.death_turn)
        self.assertIsNone(self.source.death_cause)

    def test_verify_success(self):
        expected = InternalState.from_inhabitant(self.source)

        self.source.hunger = 0
        self.source.thirst = 0
        self.source.food = 0

        expected.apply_to(self.destination)

        self.assertTrue(
            self.transfer_system.verify(expected, self.destination)
        )

    def test_verify_failure(self):
        expected = InternalState.from_inhabitant(self.source)

        self.assertFalse(
            self.transfer_system.verify(expected, self.destination)
        )

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            self.transfer_system.transfer(
                self.source,
                self.destination,
                mode="merge"
            )

    def test_same_source_and_destination(self):
        with self.assertRaises(ValueError):
            self.transfer_system.transfer(
                self.source,
                self.source
            )

    def test_move_preserves_position(self):
        original_position = (self.source.x, self.source.y)

        self.transfer_system.transfer(
            self.source,
            self.destination,
            mode="move"
        )

        self.assertEqual(
            (self.source.x, self.source.y),
            original_position
        )

    def test_copy_overwrites_destination_state(self):
        self.destination.hunger = 50
        self.destination.thirst = 45
        self.destination.food = 2

        self.transfer_system.transfer(
            self.source,
            self.destination,
            mode="copy"
        )

        self.assertEqual(self.destination.hunger, 25)
        self.assertEqual(self.destination.thirst, 15)
        self.assertEqual(self.destination.food, 8)


if __name__ == "__main__":
    unittest.main()