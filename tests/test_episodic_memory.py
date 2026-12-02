
import unittest

from inhabitants.episodic_memory import EpisodicMemory


class TestEpisodicMemory(unittest.TestCase):

    def setUp(self):
        self.memory = EpisodicMemory()

    def create_experience(self, turn, action):
        return self.memory.record(
            turn=turn,
            observation={"crop_distance": 1},
            internal_state_before={
                "hunger": 15,
                "thirst": 10
            },
            action=action,
            resulting_state={
                "hunger": 16,
                "thirst": 11
            },
            outcome={"action_completed": True},
            reward=1.0,
            success=True
        )

    def test_record_experience(self):
        experience = self.create_experience(1, "harvest")

        self.assertEqual(self.memory.count(), 1)
        self.assertEqual(experience.action, "harvest")

    def test_unique_experience_ids(self):
        first = self.create_experience(1, "harvest")
        second = self.create_experience(2, "eat")

        self.assertNotEqual(
            first.experience_id,
            second.experience_id
        )

    def test_retrieve_recent_experiences(self):
        self.create_experience(1, "harvest")
        self.create_experience(2, "eat")
        self.create_experience(3, "drink")

        recent = self.memory.get_recent(2)

        self.assertEqual(len(recent), 2)
        self.assertEqual(recent[0].action, "eat")
        self.assertEqual(recent[1].action, "drink")

    def test_retrieve_by_action(self):
        self.create_experience(1, "harvest")
        self.create_experience(2, "eat")
        self.create_experience(3, "harvest")

        results = self.memory.get_by_action("harvest")

        self.assertEqual(len(results), 2)

    def test_retrieve_by_turn(self):
        self.create_experience(1, "harvest")
        self.create_experience(2, "eat")

        results = self.memory.get_by_turn(2)

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].action, "eat")

    def test_serialization(self):
        self.create_experience(1, "harvest")

        saved_data = self.memory.to_dict()
        restored_memory = EpisodicMemory.from_dict(saved_data)

        self.assertEqual(restored_memory.count(), 1)
        self.assertEqual(
            restored_memory.get_all()[0].action,
            "harvest"
        )

    def test_clear_memory(self):
        self.create_experience(1, "harvest")

        self.memory.clear()

        self.assertEqual(self.memory.count(), 0)

    def test_invalid_turn(self):
        with self.assertRaises(ValueError):
            self.memory.record(
                turn=-1,
                observation={},
                internal_state_before={},
                action="wait",
                resulting_state={},
                outcome={},
                reward=0
            )

    def test_invalid_action(self):
        with self.assertRaises(ValueError):
            self.memory.record(
                turn=1,
                observation={},
                internal_state_before={},
                action="",
                resulting_state={},
                outcome={},
                reward=0
            )

    def test_negative_recent_limit(self):
        with self.assertRaises(ValueError):
            self.memory.get_recent(-1)


if __name__ == "__main__":
    unittest.main()
