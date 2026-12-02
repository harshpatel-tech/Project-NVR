
import tempfile
import unittest

from inhabitants.inhabitant import Inhabitant
from inhabitants.knowledge import KnowledgeBase


class TestInhabitant(unittest.TestCase):

    def test_inhabitant_creation(self):
        inhabitant = Inhabitant("A", 0, 0)

        self.assertIsNotNone(inhabitant)
        self.assertIsInstance(inhabitant.knowledge, KnowledgeBase)

    def test_inhabitant_has_episodic_memory(self):
        inhabitant = Inhabitant("A", 0, 0)

        self.assertIsNotNone(inhabitant.episodic_memory)

    def test_inhabitant_records_experience(self):
        inhabitant = Inhabitant("A", 0, 0)

        experience = inhabitant.record_experience(
            turn=1,
            observation={"hunger": 20},
            internal_state_before={"hunger": 20},
            action="eat",
            resulting_state={"hunger": 10},
            outcome="hunger decreased",
            reward=1,
            success=True
        )

        self.assertIsNotNone(experience)
        self.assertEqual(
            len(inhabitant.get_experience_history()),
            1
        )

    def test_inhabitants_have_independent_episodic_memory(self):
        a = Inhabitant("A", 0, 0)
        b = Inhabitant("B", 1, 1)

        a.record_experience(
            turn=1,
            observation={},
            internal_state_before={},
            action="eat",
            resulting_state={},
            outcome="ate food",
            reward=1
        )

        self.assertEqual(len(a.get_experience_history()), 1)
        self.assertEqual(len(b.get_experience_history()), 0)

    def test_inhabitants_have_independent_knowledge(self):
        a = Inhabitant("A", 0, 0)
        b = Inhabitant("B", 1, 1)

        a.record_knowledge(
            "water",
            "location",
            "north",
            "experience_1"
        )

        self.assertEqual(
            a.get_knowledge("water", "location"),
            "north"
        )

        self.assertIsNone(
            b.get_knowledge("water", "location")
        )

    def test_inhabitant_records_knowledge(self):
        inhabitant = Inhabitant("A", 0, 0)

        record = inhabitant.record_knowledge(
            "crop",
            "growth",
            "grows",
            "experience_1"
        )

        self.assertEqual(record.total_observations, 1)

    def test_inhabitant_stores_multiple_observations(self):
        inhabitant = Inhabitant("A", 0, 0)

        inhabitant.record_knowledge(
            "crop",
            "growth",
            "grows",
            "experience_1"
        )

        inhabitant.record_knowledge(
            "crop",
            "growth",
            "grows",
            "experience_2"
        )

        record = inhabitant.knowledge.get_record(
            "crop",
            "growth"
        )

        self.assertEqual(record.total_observations, 2)

    def test_knowledge_survives_save_and_restore(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            original = Inhabitant("A", 0, 0)
            original.save_dir = temp_dir

            original.record_knowledge(
                "water",
                "location",
                "east",
                "experience_1"
            )

            original.save_learning()

            restored = Inhabitant("A", 0, 0)
            restored.save_dir = temp_dir
            restored.load_learning()

            self.assertEqual(
                restored.get_knowledge("water", "location"),
                "east"
            )

    def test_episodic_memory_survives_save_and_restore(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            original = Inhabitant("A", 0, 0)
            original.save_dir = temp_dir

            original.record_experience(
                turn=1,
                observation={"hunger": 20},
                internal_state_before={"hunger": 20},
                action="eat",
                resulting_state={"hunger": 10},
                outcome="ate food",
                reward=1
            )

            original.save_learning()

            restored = Inhabitant("A", 0, 0)
            restored.save_dir = temp_dir
            restored.load_learning()

            self.assertEqual(
                len(restored.get_experience_history()),
                1
            )

    def test_missing_knowledge_file_is_supported(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            inhabitant = Inhabitant("A", 0, 0)
            inhabitant.save_dir = temp_dir

            inhabitant.load_learning()

            self.assertEqual(
                inhabitant.knowledge.count(),
                0
            )


    def test_inhabitant_has_learning_system(self):
        inhabitant = Inhabitant("A", 0, 0)

        self.assertIs(
            inhabitant.learning_system.knowledge_base,
            inhabitant.knowledge
        )

    def test_inhabitant_learns_from_experience(self):
        inhabitant = Inhabitant("A", 0, 0)

        experience = inhabitant.record_experience(
            turn=1,
            observation={"water_seen": True},
            internal_state_before={"thirst": 20},
            action="move_north",
            resulting_state={"thirst": 20},
            outcome="observed water in the north",
            reward=0
        )

        inhabitant.learn_from_experience(
            experience,
            [
                {
                    "subject": "water",
                    "attribute": "location",
                    "value": "north"
                }
            ]
        )

        self.assertEqual(
            inhabitant.get_knowledge("water", "location"),
            "north"
        )

    def test_learning_system_reconnects_after_restore(self):
        with tempfile.TemporaryDirectory() as temp_dir:

            original = Inhabitant("A", 0, 0)
            original.save_dir = temp_dir

            original.record_knowledge(
                "water",
                "location",
                "east",
                "experience_1"
            )

            original.save_learning()

            restored = Inhabitant("A", 0, 0)
            restored.save_dir = temp_dir
            restored.load_learning()

            self.assertIs(
                restored.learning_system.knowledge_base,
                restored.knowledge
            )

            experience = restored.record_experience(
                turn=2,
                observation={},
                internal_state_before={},
                action="wait",
                resulting_state={},
                outcome="continued observation",
                reward=0
            )

            restored.learn_from_experience(
                experience,
                [
                    {
                        "subject": "water",
                        "attribute": "location",
                        "value": "east"
                    }
                ]
            )

            record = restored.knowledge.get_record(
                "water",
                "location"
            )

            self.assertEqual(record.total_observations, 2)

if __name__ == "__main__":
    unittest.main()
