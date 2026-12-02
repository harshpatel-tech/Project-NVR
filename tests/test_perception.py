
import unittest

from inhabitants.perception import PerceptionSystem


class MockInhabitant:

    def __init__(
        self,
        x=0,
        y=0,
        hunger=0,
        thirst=0,
        food=0,
        observation_mode="directional"
    ):
        self.x = x
        self.y = y
        self.hunger = hunger
        self.thirst = thirst
        self.food = food
        self.observation_mode = observation_mode


class MockWorld:

    width = 10
    height = 10
    crops = {(2, 0), (7, 7)}
    water_sources = {(0, 3), (8, 8)}

    def find_nearest_crop(self, x, y, exclude_current=False):
        return min(
            self.crops,
            key=lambda crop: abs(x - crop[0]) + abs(y - crop[1])
        ) if self.crops else None

    def find_nearest_water(self, x, y):
        return min(
            self.water_sources,
            key=lambda water: abs(x - water[0]) + abs(y - water[1])
        ) if self.water_sources else None


class TestPerceptionSystem(unittest.TestCase):

    def setUp(self):
        self.perception = PerceptionSystem()
        self.world = MockWorld()

    def test_observes_internal_needs(self):
        inhabitant = MockInhabitant(
            hunger=22,
            thirst=12,
            food=1
        )

        result = self.perception.observe(
            inhabitant,
            self.world
        )

        self.assertEqual(result["hunger"], "critical")
        self.assertEqual(result["thirst"], "moderate")
        self.assertEqual(result["food"], 1)

    def test_observes_position(self):
        inhabitant = MockInhabitant(x=3, y=4)

        result = self.perception.observe(
            inhabitant,
            self.world
        )

        self.assertEqual(result["position"], (3, 4))

    def test_observes_resource_distances(self):
        inhabitant = MockInhabitant(x=0, y=0)

        result = self.perception.observe(
            inhabitant,
            self.world
        )

        self.assertEqual(result["crop_distance"], 2)
        self.assertEqual(result["water_distance"], 3)

    def test_observes_resource_directions(self):
        inhabitant = MockInhabitant(x=0, y=0)

        result = self.perception.observe(
            inhabitant,
            self.world
        )

        self.assertEqual(
            result["crop_direction"],
            ("east", "same")
        )

        self.assertEqual(
            result["water_direction"],
            ("same", "south")
        )

    def test_grouped_distance_observation(self):
        inhabitant = MockInhabitant(
            observation_mode="directional_grouped"
        )

        result = self.perception.observe(
            inhabitant,
            self.world
        )

        self.assertEqual(result["crop_distance"], "near")
        self.assertEqual(result["water_distance"], "medium")

    def test_observes_boundaries(self):
        inhabitant = MockInhabitant(x=0, y=0)

        result = self.perception.observe(
            inhabitant,
            self.world
        )

        self.assertTrue(result["boundaries"]["north_blocked"])
        self.assertTrue(result["boundaries"]["west_blocked"])
        self.assertFalse(result["boundaries"]["south_blocked"])
        self.assertFalse(result["boundaries"]["east_blocked"])

    def test_handles_missing_resources(self):
        self.world.crops = set()
        self.world.water_sources = set()

        inhabitant = MockInhabitant()

        result = self.perception.observe(
            inhabitant,
            self.world
        )

        self.assertIsNone(result["crop_distance"])
        self.assertIsNone(result["water_distance"])
        self.assertEqual(result["crop_direction"], (None, None))
        self.assertEqual(result["water_direction"], (None, None))

    def test_perception_does_not_change_inhabitant(self):
        inhabitant = MockInhabitant(
            hunger=10,
            thirst=15,
            food=2
        )

        original = (
            inhabitant.x,
            inhabitant.y,
            inhabitant.hunger,
            inhabitant.thirst,
            inhabitant.food
        )

        self.perception.observe(inhabitant, self.world)

        updated = (
            inhabitant.x,
            inhabitant.y,
            inhabitant.hunger,
            inhabitant.thirst,
            inhabitant.food
        )

        self.assertEqual(original, updated)

    def test_distance_categorization(self):
        self.assertEqual(
            self.perception.categorize_distance(None),
            "none"
        )
        self.assertEqual(
            self.perception.categorize_distance(0),
            "here"
        )
        self.assertEqual(
            self.perception.categorize_distance(2),
            "near"
        )
        self.assertEqual(
            self.perception.categorize_distance(4),
            "medium"
        )
        self.assertEqual(
            self.perception.categorize_distance(7),
            "far"
        )


if __name__ == "__main__":
    unittest.main()
