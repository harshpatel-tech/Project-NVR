
import unittest

from inhabitants.episodic_memory import EpisodicMemory
from inhabitants.knowledge import KnowledgeBase
from inhabitants.learning import LearningSystem


class TestLearningSystem(unittest.TestCase):

    def setUp(self):
        self.memory = EpisodicMemory()
        self.knowledge = KnowledgeBase()
        self.learning = LearningSystem(self.knowledge)

        self.experience = self.memory.record(
            turn=1,
            observation={"water_seen": True},
            internal_state_before={"thirst": 20},
            action="move_north",
            resulting_state={"thirst": 20},
            outcome="observed water in the north",
            reward=0
        )

    def test_learning_system_creation(self):
        self.assertIs(self.learning.knowledge_base, self.knowledge)

    def test_learn_from_experience(self):
        evidence = [
            {
                "subject": "water",
                "attribute": "location",
                "value": "north"
            }
        ]

        records = self.learning.learn_from_experience(
            self.experience,
            evidence
        )

        self.assertEqual(len(records), 1)
        self.assertEqual(
            self.knowledge.get_supported_value(
                "water",
                "location"
            ),
            "north"
        )

    def test_multiple_evidence_items(self):
        evidence = [
            {
                "subject": "water",
                "attribute": "location",
                "value": "north"
            },
            {
                "subject": "crop",
                "attribute": "location",
                "value": "east"
            }
        ]

        self.learning.learn_from_experience(
            self.experience,
            evidence
        )

        self.assertEqual(self.knowledge.count(), 2)

    def test_repeated_experience_is_not_double_counted(self):
        evidence = [
            {
                "subject": "water",
                "attribute": "location",
                "value": "north"
            }
        ]

        self.learning.learn_from_experience(
            self.experience,
            evidence
        )

        self.learning.learn_from_experience(
            self.experience,
            evidence
        )

        record = self.knowledge.get_record(
            "water",
            "location"
        )

        self.assertEqual(record.total_observations, 1)

    def test_contradictory_evidence_is_retained(self):
        second_experience = self.memory.record(
            turn=2,
            observation={},
            internal_state_before={},
            action="move_south",
            resulting_state={},
            outcome="observed water in the south",
            reward=0
        )

        self.learning.learn_from_experience(
            self.experience,
            [
                {
                    "subject": "water",
                    "attribute": "location",
                    "value": "north"
                }
            ]
        )

        self.learning.learn_from_experience(
            second_experience,
            [
                {
                    "subject": "water",
                    "attribute": "location",
                    "value": "south"
                }
            ]
        )

        record = self.knowledge.get_record(
            "water",
            "location"
        )

        self.assertEqual(record.total_observations, 2)
        self.assertIsNone(record.most_supported_value())

    def test_empty_evidence(self):
        records = self.learning.learn_from_experience(
            self.experience,
            []
        )

        self.assertEqual(records, [])
        self.assertEqual(self.knowledge.count(), 0)

    def test_invalid_evidence_type(self):
        with self.assertRaises(TypeError):
            self.learning.learn_from_experience(
                self.experience,
                "not a list"
            )

    def test_missing_evidence_fields(self):
        with self.assertRaises(ValueError):
            self.learning.learn_from_experience(
                self.experience,
                [{"subject": "water"}]
            )


if __name__ == "__main__":
    unittest.main()
