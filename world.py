import random
import pickle
import os
import time


from agent import Agent


class World:

    def __init__(self):
        self.width = 10
        self.height = 10
        self.turn = 0
        self.missed_turns = 0


        self.crops = {
            (2, 2), (7, 2),
            (2, 7), (7, 7),
            (5, 5)
        }

        self.max_crops = 20

        self.water_sources = [(4, 4), (8, 8)]


        self.agents = [
            Agent("A", 0, 0),
            Agent("B", 9, 0),
            Agent("C", 0, 9),
            Agent("D", 9, 9),
            Agent("E", 5, 0)
        ]

    def save_world(self):

        world_data = {
            "turn": self.turn,
            "last_saved_at": time.time(),
            "crops": self.crops,
            "water_sources": self.water_sources,
            "agents": [
                {
                    "name": agent.name,
                    "x": agent.x,
                    "y": agent.y,
                    "hunger": agent.hunger,
                    "thirst": agent.thirst,
                    "food": agent.food
                }
                for agent in self.agents
            ]
        }

        with open("world_state.pkl", "wb") as file:
            pickle.dump(world_data, file)

        # World state saved silently.

    def load_world(self):

        if os.path.exists("world_state.pkl"):

            with open("world_state.pkl", "rb") as file:
                world_data = pickle.load(file)

            self.turn = world_data["turn"]
            self.crops = world_data["crops"]
            self.water_sources = world_data["water_sources"]

            for agent, saved_agent in zip(self.agents, world_data["agents"]):
                agent.x = saved_agent["x"]
                agent.y = saved_agent["y"]
                agent.hunger = saved_agent["hunger"]
                agent.thirst = saved_agent["thirst"]
                agent.food = saved_agent["food"]

            print("World state restored successfully!")

            # Calculate offline progression
            current_time = time.time()

            last_saved_at = world_data.get("last_saved_at", current_time)

            elapsed_seconds = current_time - last_saved_at

            self.missed_turns = int(elapsed_seconds // 60)

            print(f"Offline time: {elapsed_seconds / 60:.2f} minutes")
            print(f"Missed turns: {self.missed_turns}")

        else:
            print("No saved world found. Starting a new world.")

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

            if len(self.crops) >= self.max_crops:
                break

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

        # Save each inhabitant's learning
        for agent in self.agents:
            agent.save_learning()

        # Save the world state
        self.save_world()