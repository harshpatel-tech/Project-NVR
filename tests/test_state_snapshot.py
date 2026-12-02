import unittest

from inhabitants.inhabitant import Inhabitant
from inhabitants.internal_state import InternalState
from inhabitants.state_snapshot import StateSnapshotSystem


class TestStateSnapshotSystem(unittest.TestCase):

    def setUp(self):
        self.inhabitant = Inhabitant("A", 0, 0)
        self.snapshot_system = StateSnapshotSystem()

        self.inhabitant.hunger = 25
        self.inhabitant.thirst = 15
        self.inhabitant.food = 8

    def test_create_snapshot(self):
        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        self.assertEqual(snapshot["inhabitant_name"], "A")
        self.assertEqual(snapshot["state"]["hunger"], 25)

    def test_snapshot_has_unique_ids(self):
        first = self.snapshot_system.create_snapshot(
            self.inhabitant
        )
        second = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        self.assertNotEqual(
            first["snapshot_id"],
            second["snapshot_id"]
        )

    def test_snapshot_preserves_original_state(self):
        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        self.inhabitant.hunger = 50

        self.assertEqual(snapshot["state"]["hunger"], 25)

    def test_restore_snapshot(self):
        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        self.inhabitant.hunger = 50
        self.inhabitant.thirst = 40
        self.inhabitant.food = 2

        self.snapshot_system.restore_snapshot(
            snapshot["snapshot_id"],
            self.inhabitant
        )

        self.assertEqual(self.inhabitant.hunger, 25)
        self.assertEqual(self.inhabitant.thirst, 15)
        self.assertEqual(self.inhabitant.food, 8)

    def test_restore_death_information(self):
        self.inhabitant.alive = False
        self.inhabitant.death_turn = 30
        self.inhabitant.death_cause = "hunger"

        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        self.inhabitant.alive = True
        self.inhabitant.death_turn = None
        self.inhabitant.death_cause = None

        self.snapshot_system.restore_snapshot(
            snapshot["snapshot_id"],
            self.inhabitant
        )

        self.assertFalse(self.inhabitant.alive)
        self.assertEqual(self.inhabitant.death_turn, 30)
        self.assertEqual(self.inhabitant.death_cause, "hunger")

    def test_get_snapshot(self):
        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        retrieved = self.snapshot_system.get_snapshot(
            snapshot["snapshot_id"]
        )

        self.assertEqual(retrieved, snapshot)

    def test_get_snapshot_returns_independent_copy(self):
        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        retrieved = self.snapshot_system.get_snapshot(
            snapshot["snapshot_id"]
        )

        retrieved["state"]["hunger"] = 999

        stored = self.snapshot_system.get_snapshot(
            snapshot["snapshot_id"]
        )

        self.assertEqual(stored["state"]["hunger"], 25)

    def test_restore_does_not_change_position(self):
        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        self.inhabitant.x = 7
        self.inhabitant.y = 8

        self.snapshot_system.restore_snapshot(
            snapshot["snapshot_id"],
            self.inhabitant
        )

        self.assertEqual(self.inhabitant.x, 7)
        self.assertEqual(self.inhabitant.y, 8)

    def test_missing_snapshot_raises_error(self):
        with self.assertRaises(KeyError):
            self.snapshot_system.get_snapshot(999)

    def test_restore_missing_snapshot_raises_error(self):
        with self.assertRaises(KeyError):
            self.snapshot_system.restore_snapshot(
                999,
                self.inhabitant
            )

    def test_delete_snapshot(self):
        snapshot = self.snapshot_system.create_snapshot(
            self.inhabitant
        )

        self.snapshot_system.delete_snapshot(
            snapshot["snapshot_id"]
        )

        self.assertEqual(self.snapshot_system.count(), 0)

    def test_clear_snapshots(self):
        self.snapshot_system.create_snapshot(self.inhabitant)
        self.snapshot_system.create_snapshot(self.inhabitant)

        self.snapshot_system.clear()

        self.assertEqual(self.snapshot_system.count(), 0)

    def test_snapshot_does_not_modify_inhabitant(self):
        original_state = InternalState.from_inhabitant(
            self.inhabitant
        ).to_dict()

        self.snapshot_system.create_snapshot(self.inhabitant)

        current_state = InternalState.from_inhabitant(
            self.inhabitant
        ).to_dict()

        self.assertEqual(original_state, current_state)


if __name__ == "__main__":
    unittest.main()