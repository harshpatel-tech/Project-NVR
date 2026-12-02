import unittest

from inhabitants.internal_state import InternalState
from inhabitants.inhabitant import Inhabitant
from inhabitants.transfer_experiment import TransferExperimentRecorder


class TestTransferExperimentRecorder(unittest.TestCase):

    def setUp(self):
        self.recorder = TransferExperimentRecorder()

        self.source = Inhabitant("A", 0, 0)
        self.destination = Inhabitant("B", 5, 5)

    def test_records_experiment(self):
        state_a = InternalState.from_inhabitant(self.source)
        state_b = InternalState.from_inhabitant(self.destination)

        record = self.recorder.record_experiment(
            "A", "B", "copy",
            state_a, state_b,
            state_a, state_b,
            True
        )

        self.assertEqual(record["source"], "A")
        self.assertEqual(record["destination"], "B")
        self.assertEqual(record["mode"], "copy")

    def test_records_verification_result(self):
        state_a = InternalState.from_inhabitant(self.source)
        state_b = InternalState.from_inhabitant(self.destination)

        record = self.recorder.record_experiment(
            "A", "B", "copy",
            state_a, state_b,
            state_a, state_b,
            False
        )

        self.assertFalse(record["verification"])

    def test_detects_source_changes(self):
        before = InternalState(hunger=20)
        after = InternalState(hunger=0)

        destination = InternalState()

        record = self.recorder.record_experiment(
            "A", "B", "move",
            before, destination,
            after, destination,
            True
        )

        self.assertIn("hunger", record["source_changed_fields"])

    def test_detects_destination_changes(self):
        source = InternalState()

        before = InternalState(hunger=40)
        after = InternalState(hunger=20)

        record = self.recorder.record_experiment(
            "A", "B", "copy",
            source, before,
            source, after,
            True
        )

        self.assertIn(
            "hunger",
            record["destination_changed_fields"]
        )

    def test_unchanged_fields_are_not_reported(self):
        state = InternalState(hunger=10)

        record = self.recorder.record_experiment(
            "A", "B", "copy",
            state, state,
            state, state,
            True
        )

        self.assertEqual(record["source_changed_fields"], {})
        self.assertEqual(record["destination_changed_fields"], {})

    def test_assigns_record_ids(self):
        state = InternalState()

        first = self.recorder.record_experiment(
            "A", "B", "copy",
            state, state, state, state, True
        )

        second = self.recorder.record_experiment(
            "A", "B", "move",
            state, state, state, state, True
        )

        self.assertEqual(first["record_id"], 1)
        self.assertEqual(second["record_id"], 2)

    def test_rejects_invalid_mode(self):
        state = InternalState()

        with self.assertRaises(ValueError):
            self.recorder.record_experiment(
                "A", "B", "merge",
                state, state, state, state, True
            )

    def test_rejects_invalid_snapshot(self):
        state = InternalState()

        with self.assertRaises(TypeError):
            self.recorder.record_experiment(
                "A", "B", "copy",
                {}, state, state, state, True
            )

    def test_rejects_same_inhabitant(self):
        state = InternalState()

        with self.assertRaises(ValueError):
            self.recorder.record_experiment(
                "A", "A", "copy",
                state, state, state, state, True
            )

    def test_get_all_and_clear(self):
        state = InternalState()

        self.recorder.record_experiment(
            "A", "B", "copy",
            state, state, state, state, True
        )

        self.assertEqual(self.recorder.count(), 1)
        self.assertEqual(len(self.recorder.get_all_records()), 1)

        self.recorder.clear()

        self.assertEqual(self.recorder.count(), 0)

    def test_get_recent_records(self):
        state = InternalState()

        for _ in range(3):
            self.recorder.record_experiment(
                "A", "B", "copy",
                state, state, state, state, True
            )

        self.assertEqual(len(self.recorder.get_recent_records(2)), 2)
        self.assertEqual(self.recorder.get_recent_records(0), [])

    def test_invalid_recent_limit(self):
        with self.assertRaises(ValueError):
            self.recorder.get_recent_records(-1)


if __name__ == "__main__":
    unittest.main()