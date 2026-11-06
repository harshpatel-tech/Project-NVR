
import random
from agent import Agent


class World:

    def __init__(self):
        self.width = 10
        self.height = 10
        self.turn = 0


        self.crops = {
            (2, 2), (7, 2),
            (2, 7), (7, 7),
            (5, 5)
        }


        self.agents = [
            Agent("A", 0, 0),
            Agent("B", 9, 0),
            Agent("C", 0, 9),
            Agent("D", 9, 9),
            Agent("E", 5, 0)
        ]

    def find_nearest_crop(self, x, y, exclude_current=False):

        available = [
            crop for crop in self.crops
            if not (exclude_current and crop == (x, y))
        ]

        if not available:
            return None

        return min(
            available,
            key=lambda crop:
            abs(crop[0] - x) + abs(crop[1] - y)
        )

    def step(self):

        self.turn += 1

        print(f"\n========== TURN {self.turn} ==========")

        for agent in self.agents:

            agent.hunger += 1

            action, target = agent.choose_action(self)

            if action == "eat":
                agent.food -= 1
                agent.hunger = max(0, agent.hunger - 4)

            elif action == "harvest":
                self.crops.remove((agent.x, agent.y))
                agent.food += 1

            elif action == "move":
                agent.x, agent.y = target

            agent.remember(f"Turn {self.turn}: {action}")

            print(
                f"{agent.name}: {action} | "
                f"Position: ({agent.x}, {agent.y}) | "
                f"Hunger: {agent.hunger} | "
                f"Food: {agent.food}"
            )


        if self.turn % 5 == 0:

            empty_positions = [
                (x, y)
                for x in range(self.width)
                for y in range(self.height)
                if (x, y) not in self.crops
            ]

            if empty_positions:
                new_crop = random.choice(empty_positions)
                self.crops.add(new_crop)

                print("A new crop has grown!")
