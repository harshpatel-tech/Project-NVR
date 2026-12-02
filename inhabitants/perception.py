
class PerceptionSystem:

    @staticmethod
    def categorize_need(value):
        if value < 5:
            return "very_low"
        elif value < 10:
            return "low"
        elif value < 15:
            return "moderate"
        elif value < 20:
            return "elevated"
        elif value < 25:
            return "critical"
        elif value < 35:
            return "danger"
        elif value < 45:
            return "severe"
        elif value < 55:
            return "extreme"
        else:
            return "near_death"

    @staticmethod
    def categorize_distance(distance):
        if distance is None:
            return "none"
        elif distance == 0:
            return "here"
        elif distance <= 2:
            return "near"
        elif distance <= 5:
            return "medium"
        else:
            return "far"

    @staticmethod
    def calculate_distance(position_a, position_b):
        if position_b is None:
            return None

        return (
            abs(position_a[0] - position_b[0])
            + abs(position_a[1] - position_b[1])
        )

    @staticmethod
    def observe_direction(position, target):
        if target is None:
            return None, None

        x, y = position
        target_x, target_y = target

        if target_x > x:
            horizontal = "east"
        elif target_x < x:
            horizontal = "west"
        else:
            horizontal = "same"

        if target_y > y:
            vertical = "south"
        elif target_y < y:
            vertical = "north"
        else:
            vertical = "same"

        return horizontal, vertical

    def observe(self, inhabitant, world):
        """
        Collect information currently observable by an inhabitant.

        This component does not select actions or modify the world.
        """

        position = (inhabitant.x, inhabitant.y)

        nearest_crop = world.find_nearest_crop(
            inhabitant.x,
            inhabitant.y,
            exclude_current=False
        )

        nearest_water = world.find_nearest_water(
            inhabitant.x,
            inhabitant.y
        )

        crop_distance = self.calculate_distance(
            position,
            nearest_crop
        )

        water_distance = self.calculate_distance(
            position,
            nearest_water
        )

        crop_horizontal, crop_vertical = self.observe_direction(
            position,
            nearest_crop
        )

        water_horizontal, water_vertical = self.observe_direction(
            position,
            nearest_water
        )

        if inhabitant.observation_mode == "directional_grouped":
            crop_distance = self.categorize_distance(crop_distance)
            water_distance = self.categorize_distance(water_distance)

        return {
            "position": position,
            "hunger": self.categorize_need(inhabitant.hunger),
            "thirst": self.categorize_need(inhabitant.thirst),
            "food": inhabitant.food,
            "crop_distance": crop_distance,
            "water_distance": water_distance,
            "crop_direction": (
                crop_horizontal,
                crop_vertical
            ),
            "water_direction": (
                water_horizontal,
                water_vertical
            ),
            "boundaries": {
                "north_blocked": inhabitant.y == 0,
                "south_blocked": inhabitant.y == world.height - 1,
                "west_blocked": inhabitant.x == 0,
                "east_blocked": inhabitant.x == world.width - 1
            }
        }
