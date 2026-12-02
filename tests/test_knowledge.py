
import unittest

from inhabitants.knowledge import KnowledgeBase


class TestKnowledgeBase(unittest.TestCase):

    def setUp(self):
        self.knowledge = KnowledgeBase()

    def add_observation(self, value, experience_id):
        return self.knowledge.observe(
            subject="location_4_4",
            attribute="water_present",
            value=value,
            experience_id=experience_id
        )

    def add_provenance_observation(
        self,
        value,
        experience_id,
        source="environment_snapshot",
        evidence_type="direct_observation",
        turn=5
    ):
        return self.knowledge.observe(
            subject="location_4_4",
            attribute="water_present",
            value=value,
            experience_id=experience_id,
            provenance={
                "source": source,
                "evidence_type": evidence_type,
                "turn": turn
            }
        )

    # --------------------------------------
    # EXISTING KNOWLEDGE TESTS
    # --------------------------------------

    def test_create_knowledge_record(self):
        self.add_observation(True, "E1")

        self.assertEqual(self.knowledge.count(), 1)

    def test_store_multiple_observations(self):
        self.add_observation(True, "E1")
        self.add_observation(True, "E2")

        record = self.knowledge.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(record.evidence[True], 2)

    def test_confidence_calculation(self):
        self.add_observation(True, "E1")
        self.add_observation(True, "E2")
        self.add_observation(False, "E3")

        confidence = self.knowledge.get_confidence(
            "location_4_4",
            "water_present",
            True
        )

        self.assertAlmostEqual(confidence, 2 / 3)

    def test_contradictory_evidence(self):
        self.add_observation(True, "E1")
        self.add_observation(False, "E2")

        record = self.knowledge.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(record.evidence[True], 1)
        self.assertEqual(record.evidence[False], 1)

    def test_revise_most_supported_value(self):
        self.add_observation(True, "E1")
        self.add_observation(True, "E2")
        self.add_observation(False, "E3")

        self.assertIs(
            self.knowledge.get_supported_value(
                "location_4_4",
                "water_present"
            ),
            True
        )

        self.add_observation(False, "E4")

        self.assertIsNone(
            self.knowledge.get_supported_value(
                "location_4_4",
                "water_present"
            )
        )

        self.add_observation(False, "E5")

        self.assertIs(
            self.knowledge.get_supported_value(
                "location_4_4",
                "water_present"
            ),
            False
        )

    def test_duplicate_experience_is_not_counted_twice(self):
        self.add_observation(True, "E1")
        self.add_observation(False, "E1")

        record = self.knowledge.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(record.total_observations, 1)
        self.assertEqual(record.evidence[True], 1)

    def test_different_attributes_are_separate(self):
        self.knowledge.observe(
            "location_4_4",
            "water_present",
            True,
            "E1"
        )

        self.knowledge.observe(
            "location_4_4",
            "crop_present",
            False,
            "E2"
        )

        self.assertEqual(self.knowledge.count(), 2)

    def test_unknown_knowledge(self):
        self.assertIsNone(
            self.knowledge.get_record(
                "unknown_location",
                "water_present"
            )
        )

        self.assertEqual(
            self.knowledge.get_confidence(
                "unknown_location",
                "water_present",
                True
            ),
            0.0
        )

    def test_serialization_and_restoration(self):
        self.add_observation(True, "E1")
        self.add_observation(False, "E2")

        saved_data = self.knowledge.to_dict()
        restored = KnowledgeBase.from_dict(saved_data)

        record = restored.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(record.evidence[True], 1)
        self.assertEqual(record.evidence[False], 1)
        self.assertEqual(record.experience_ids, ["E1", "E2"])

    def test_invalid_subject(self):
        with self.assertRaises(ValueError):
            self.knowledge.observe(
                "",
                "water_present",
                True,
                "E1"
            )

    # --------------------------------------
    # PROVENANCE TESTS
    # --------------------------------------

    def test_stores_evidence_provenance(self):
        self.add_provenance_observation(
            True,
            "E1",
            turn=10
        )

        record = self.knowledge.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(len(record.evidence_history), 1)

        entry = record.evidence_history[0]

        self.assertEqual(entry["value"], True)
        self.assertEqual(entry["experience_id"], "E1")
        self.assertEqual(entry["source"], "environment_snapshot")
        self.assertEqual(entry["evidence_type"], "direct_observation")
        self.assertEqual(entry["turn"], 10)

    def test_stores_multiple_provenance_entries(self):
        self.add_provenance_observation(
            True,
            "E1",
            turn=5
        )

        self.add_provenance_observation(
            False,
            "E2",
            turn=8
        )

        record = self.knowledge.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(len(record.evidence_history), 2)
        self.assertEqual(record.evidence_history[0]["value"], True)
        self.assertEqual(record.evidence_history[1]["value"], False)

    def test_duplicate_experience_does_not_duplicate_history(self):
        self.add_provenance_observation(True, "E1")
        self.add_provenance_observation(False, "E1")

        record = self.knowledge.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(len(record.evidence_history), 1)
        self.assertEqual(record.evidence_history[0]["value"], True)

    def test_preserves_provenance_during_serialization(self):
        self.add_provenance_observation(
            True,
            "E1",
            source="environment_snapshot",
            turn=12
        )

        saved_data = self.knowledge.to_dict()
        restored = KnowledgeBase.from_dict(saved_data)

        original_record = self.knowledge.get_record(
            "location_4_4",
            "water_present"
        )

        restored_record = restored.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(
            original_record.evidence_history,
            restored_record.evidence_history
        )

    def test_old_serialized_data_without_history(self):
        old_data = {
            "records": [{
                "record_id": "old_record",
                "subject": "location_4_4",
                "attribute": "water_present",
                "evidence": [
                    {"value": True, "count": 2},
                    {"value": False, "count": 1}
                ],
                "experience_ids": ["E1", "E2", "E3"]
            }]
        }

        restored = KnowledgeBase.from_dict(old_data)

        record = restored.get_record(
            "location_4_4",
            "water_present"
        )

        self.assertEqual(record.evidence[True], 2)
        self.assertEqual(record.evidence[False], 1)
        self.assertEqual(record.total_observations, 3)
        self.assertEqual(record.evidence_history, [])


if __name__ == "__main__":
    unittest.main()
