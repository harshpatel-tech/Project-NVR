
import unittest
from types import SimpleNamespace

from inhabitants.evidence_extractor import EvidenceExtractor


class TestEvidenceExtractor(unittest.TestCase):

    def setUp(self):
        self.extractor = EvidenceExtractor()

    def make_experience(self):
        return SimpleNamespace(
            experience_id="test_001",
            turn=5,
            observation={
                "position": (4, 4),
                "hunger": "low",
                "thirst": "high",
                "crop_distance": "near",
                "water_distance": "here",
                "crop_direction": ("north", "west"),
                "water_direction": ("here", "here")
            },
            action="drink",
            success=True
        )

    # --------------------------------------
    # EXISTING EXTRACTION TESTS
    # --------------------------------------

    def test_extracts_perceived_information(self):
        experience = self.make_experience()

        evidence = self.extractor.extract(experience)

        attributes = {
            item["attribute"] for item in evidence
        }

        self.assertIn("perceived_crop_distance", attributes)
        self.assertIn("perceived_water_distance", attributes)
        self.assertIn("perceived_hunger", attributes)

    def test_records_action_outcome(self):
        experience = self.make_experience()

        evidence = self.extractor.extract(experience)

        action_evidence = [
            item for item in evidence
            if item["attribute"] == "action_drink_success"
        ]

        self.assertEqual(len(action_evidence), 1)
        self.assertTrue(action_evidence[0]["value"])

    def test_records_environment_snapshot(self):
        experience = self.make_experience()

        experience.observation["environment_snapshot"] = {
            "position": (4, 4),
            "crop_present": False,
            "water_present": True
        }

        evidence = self.extractor.extract(experience)

        water = [
            item for item in evidence
            if item["attribute"] == "water_present"
        ]

        self.assertEqual(len(water), 1)
        self.assertTrue(water[0]["value"])

    def test_preserves_resource_absence_snapshot(self):
        experience = self.make_experience()

        experience.observation["environment_snapshot"] = {
            "position": (4, 4),
            "crop_present": False,
            "water_present": False
        }

        evidence = self.extractor.extract(experience)

        crop = [
            item for item in evidence
            if item["attribute"] == "crop_present"
        ]

        water = [
            item for item in evidence
            if item["attribute"] == "water_present"
        ]

        self.assertFalse(crop[0]["value"])
        self.assertFalse(water[0]["value"])

    def test_does_not_require_world(self):
        experience = self.make_experience()

        evidence = self.extractor.extract(experience)

        attributes = {
            item["attribute"] for item in evidence
        }

        self.assertNotIn("water_present", attributes)

    def test_rejects_invalid_experience(self):
        with self.assertRaises(ValueError):
            self.extractor.extract({})

    # --------------------------------------
    # PROVENANCE TESTS
    # --------------------------------------

    def test_perception_evidence_has_provenance(self):
        experience = self.make_experience()

        evidence = self.extractor.extract(experience)

        item = next(
            item for item in evidence
            if item["attribute"] == "perceived_hunger"
        )

        self.assertEqual(
            item["source"],
            "recorded_perception"
        )

        self.assertEqual(
            item["evidence_type"],
            "direct_observation"
        )

        self.assertEqual(
            item["experience_id"],
            "test_001"
        )

        self.assertEqual(item["turn"], 5)

    def test_environment_snapshot_has_provenance(self):
        experience = self.make_experience()

        experience.observation["environment_snapshot"] = {
            "position": (4, 4),
            "crop_present": True,
            "water_present": False
        }

        evidence = self.extractor.extract(experience)

        item = next(
            item for item in evidence
            if item["attribute"] == "crop_present"
        )

        self.assertEqual(
            item["source"],
            "environment_snapshot"
        )

        self.assertEqual(
            item["evidence_type"],
            "direct_observation"
        )

        self.assertEqual(item["turn"], 5)

    def test_action_outcome_has_provenance(self):
        experience = self.make_experience()

        evidence = self.extractor.extract(experience)

        item = next(
            item for item in evidence
            if item["attribute"] == "action_drink_success"
        )

        self.assertEqual(
            item["source"],
            "recorded_action_outcome"
        )

        self.assertEqual(
            item["evidence_type"],
            "direct_observation"
        )

        self.assertEqual(
            item["experience_id"],
            "test_001"
        )

    def test_all_evidence_contains_required_provenance(self):
        experience = self.make_experience()

        evidence = self.extractor.extract(experience)

        required_fields = {
            "subject",
            "attribute",
            "value",
            "source",
            "evidence_type",
            "experience_id",
            "turn"
        }

        for item in evidence:
            self.assertTrue(
                required_fields.issubset(item.keys())
            )


if __name__ == "__main__":
    unittest.main()
