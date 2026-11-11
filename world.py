import random
import pickle
import os
import time

from agent import Agent


class World:

    def __init__(self, save_dir=".", observation_mode="directional"):
        self.save_dir = save_dir
        os.makedirs(self.save_dir, exist_ok=True)

        self.width = 10
        self.height = 10
        self.turn = 0
        self.missed_turns = 0
        self.death_penalty = 30

        self.crops = {
            (2, 2), (7, 2),
            (2, 7), (7, 7),
            (5, 5)
        }

        self.max_crops = 20

        self.water_sources = [(4, 4), (8, 8)]

        self.agents = [
            Agent("A", 0, 0, self.save_dir, "directional_grouped"),
            Agent("B", 9, 0, self.save_dir, "directional_grouped"),
            Agent("C", 0, 9, self.save_dir, "directional_grouped"),
            Agent("D", 9, 9, self.save_dir, "directional_grouped"),
            Agent("E", 5, 0, self.save_dir, "directional_grouped")
        ]

        # v0.10: Track food-related actions
        self.food_action_counts = {
            agent.name: {
                "harvest": 0,
                "eat": 0
            }
            for agent in self.agents
        }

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
                    "food": agent.food,
                    "alive": agent.alive,
                    "death_turn": agent.death_turn,
                    "death_cause": agent.death_cause,
                    "current_goal": agent.current_goal
                }
                for agent in self.agents
            ]
        }

        filename = os.path.join(
            self.save_dir, "world_state.pkl"
        )

        with open(filename, "wb") as file:
            pickle.dump(world_data, file)

    def load_world(self):

        filename = os.path.join(
            self.save_dir, "world_state.pkl"
        )

        if os.path.exists(filename):

            with open(filename, "rb") as file:
                world_data = pickle.load(file)

            self.turn = world_data["turn"]
            self.crops = world_data["crops"]
            self.water_sources = world_data["water_sources"]

            for agent, saved_agent in zip(
                self.agents, world_data["agents"]
            ):
                agent.x = saved_agent["x"]
                agent.y = saved_agent["y"]
                agent.hunger = saved_agent["hunger"]
                agent.thirst = saved_agent["thirst"]
                agent.food = saved_agent["food"]
                agent.alive = saved_agent.get("alive", True)
                agent.death_turn = saved_agent.get("death_turn")
                agent.death_cause = saved_agent.get("death_cause")
                agent.current_goal = saved_agent.get("current_goal")

            print("World state restored successfully!")

            current_time = time.time()

            last_saved_at = world_data.get(
                "last_saved_at", current_time
            )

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

            if not agent.alive:
                continue

            # Record needs before natural deterioration
            previous_need = agent.hunger + agent.thirst

            # Natural deterioration happens before the decision
            agent.hunger += 1
            agent.thirst += 1

            # Measure the reward cost of natural deterioration
            deterioration_reward = previous_need - (agent.hunger + agent.thirst)

            # Record the state in which the decision is made
            previous_state = agent.get_state(self)

            # Record needs at the moment of decision
            decision_need = agent.hunger + agent.thirst

            # v0.10: Complete the previous learning transition
            next_actions = agent.get_available_actions(self)

            agent.complete_transition(
                previous_state,
                next_actions,
                deterioration_reward
            )

            action, target = agent.choose_action(self)
            if (agent.x, agent.y) in self.water_sources:
                state = agent.get_state(self)

                print(
                    f"DEBUG | {agent.name} | "
                    f"Water position: {(agent.x, agent.y)} | "
                    f"Action: {action} | "
                    f"Thirst: {agent.thirst} | "
                    f"Q-values: {agent.q_table.get(state, {})}"
                )

            # Execute the chosen action

            if action == "eat":

                if agent.food > 0:
                    agent.food -= 1
                    agent.hunger = max(0, agent.hunger - 6)
                    self.food_action_counts[agent.name]["eat"] += 1

            elif action == "drink":

                if (agent.x, agent.y) in self.water_sources:
                    agent.thirst = max(0, agent.thirst - 6)

            elif action == "harvest":

                if (agent.x, agent.y) in self.crops and agent.food < 2:
                    self.crops.remove((agent.x, agent.y))
                    agent.food += 1
                    self.food_action_counts[agent.name]["harvest"] += 1

            elif action == "move_up":

                if agent.y > 0:
                    agent.y -= 1

            elif action == "move_down":

                if agent.y < self.height - 1:
                    agent.y += 1

            elif action == "move_left":

                if agent.x > 0:
                    agent.x -= 1

            elif action == "move_right":

                if agent.x < self.width - 1:
                    agent.x += 1

            elif action == "wait":
                pass

            # Calculate reward
            current_need = agent.hunger + agent.thirst

            # Reward reflects the total change in needs this turn
            reward = previous_need - current_need

            # v0.10: Measure the action's immediate effect
            action_reward = decision_need - current_need

            # Check for permanent death
            died_this_turn = False

            if agent.hunger >= agent.max_hunger:

                agent.alive = False
                agent.death_turn = self.turn
                agent.death_cause = "hunger"

                died_this_turn = True

                print(
                    f"{agent.name} has permanently died from hunger."
                )

            elif agent.thirst >= agent.max_thirst:

                agent.alive = False
                agent.death_turn = self.turn
                agent.death_cause = "thirst"

                died_this_turn = True

                print(
                    f"{agent.name} has permanently died from thirst."
                )

            # Death carries a negative learning consequence
            if died_this_turn:
                reward -= self.death_penalty

            # v0.10: Store experience for the next decision
            if agent.alive:
                agent.store_transition(previous_state, action, action_reward)
            else:
                # Death is a terminal state
                terminal_state = agent.get_state(self)

                agent.update_q_table(
                    previous_state,
                    action,
                    action_reward - self.death_penalty,
                    terminal_state,
                    []
                )

            agent.learn(reward)

            agent.remember(
                f"Turn {self.turn}: {action}"
            )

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