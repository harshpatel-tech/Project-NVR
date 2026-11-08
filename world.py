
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

        self.water_sources = [(4, 4), (8, 8)]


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

    def find_nearest_water(self, x, y):

        if not self.water_sources:
            return None

        return min(
            self.water_sources,
            key=lambda water:
            abs(water[0] - x) + abs(water[1] - y)
        )

    def step(self):

        self.turn += 1

        print(f"\n========== TURN {self.turn} ==========")

        for agent in self.agents:

            agent.hunger += 1
            agent.thirst += 1

            previous_state = agent.get_state(self)

            action, target = agent.choose_action(self)

            reward = 0
            if action == "eat":
                agent.food -= 1
                agent.hunger = max(0, agent.hunger - 6)
                reward = 5

            elif action == "drink":
                agent.thirst = max(0, agent.thirst - 6)
                reward = 5

            elif action == "harvest":
                self.crops.remove((agent.x, agent.y))
                agent.food += 1
                reward = 5

            elif action == "move":
                crop_before = self.find_nearest_crop(agent.x, agent.y)

                old_distance = abs(agent.x - crop_before[0]) + abs(agent.y - crop_before[1])

                agent.x, agent.y = target

                crop_after = self.find_nearest_crop(agent.x, agent.y)

                if crop_after is not None:
                    new_distance = abs(agent.x - crop_after[0]) + abs(agent.y - crop_after[1])

                    if new_distance < old_distance:
                        reward = 2
                    elif new_distance > old_distance:
                        reward = -1
                    else:
                        reward = 0
                else:
                    reward = 0

            elif action == "move_to_water":
                agent.x, agent.y = target
                reward = 1

            elif action == "wait":
                reward = -1

            next_state = agent.get_state(self)
            next_actions = agent.get_available_actions(self)

            agent.update_q_table(
                previous_state,
                action,
                reward,
                next_state,
                next_actions
            )
            agent.learn(reward)

            agent.remember(f"Turn {self.turn}: {action}")

            print(
                f"{agent.name} performs {action} | "
                f"Position: ({agent.x}, {agent.y}) | "
                f"Hunger: {agent.hunger} | "
                f"Thirst: {agent.thirst} | "
                f"Food: {agent.food} | "
                f"Reward: {reward}"
            )

        # Grow new crops every turn

        for _ in range(2):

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