
import random
import pickle
import os
import time

from inhabitants.inhabitant import Inhabitant
from inhabitants.perception import PerceptionSystem
from inhabitants.internal_state import InternalState


class World:

    def __init__(
        self,
        save_dir="v0.13_experiment",
        observation_mode="directional_grouped",
        restore=False
    ):

        self.save_dir = save_dir
        os.makedirs(self.save_dir, exist_ok=True)

        self.observation_mode = observation_mode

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

        self.water_sources = [
            (4, 4),
            (8, 8)
        ]

        self.agents = [
            Inhabitant("A", 0, 0, self.save_dir, self.observation_mode),
            Inhabitant("B", 9, 0, self.save_dir, self.observation_mode),
            Inhabitant("C", 0, 9, self.save_dir, self.observation_mode),
            Inhabitant("D", 9, 9, self.save_dir, self.observation_mode),
            Inhabitant("E", 5, 0, self.save_dir, self.observation_mode)
        ]

        self.perception_system = PerceptionSystem()

        self.food_action_counts = {
            agent.name: {
                "harvest": 0,
                "eat": 0
            }
            for agent in self.agents
        }

        self.drink_action_counts = {
            agent.name: 0
            for agent in self.agents
        }

        if restore:

            self.load_world()

            for agent in self.agents:
                agent.load_learning()

    # ==========================================
    # SAVE WORLD
    # ==========================================

    def save_world(self):

        world_data = {
            "turn": self.turn,
            "last_saved_at": time.time(),
            "crops": self.crops,
            "water_sources": self.water_sources,
            "food_action_counts": self.food_action_counts,
            "drink_action_counts": self.drink_action_counts,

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
            self.save_dir,
            "world_state.pkl"
        )

        with open(filename, "wb") as file:
            pickle.dump(world_data, file)

    # ==========================================
    # LOAD WORLD
    # ==========================================

    def load_world(self):

        filename = os.path.join(
            self.save_dir,
            "world_state.pkl"
        )

        if not os.path.exists(filename):

            print("No saved world found. Starting a new world.")
            return False

        with open(filename, "rb") as file:
            world_data = pickle.load(file)

        self.turn = world_data.get("turn", 0)
        self.crops = world_data.get("crops", set())

        self.water_sources = world_data.get(
            "water_sources",
            self.water_sources
        )

        self.food_action_counts = world_data.get(
            "food_action_counts",
            self.food_action_counts
        )

        self.drink_action_counts = world_data.get(
            "drink_action_counts",
            self.drink_action_counts
        )

        saved_agents = {
            saved_agent["name"]: saved_agent
            for saved_agent in world_data.get("agents", [])
        }

        for agent in self.agents:

            saved_agent = saved_agents.get(agent.name)

            if saved_agent is None:
                continue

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
            "last_saved_at",
            current_time
        )

        elapsed_seconds = max(
            0,
            current_time - last_saved_at
        )

        self.missed_turns = int(elapsed_seconds // 60)

        print(
            f"Offline time: {elapsed_seconds / 60:.2f} minutes"
        )

        print(f"Missed turns: {self.missed_turns}")

        return True

    # ==========================================
    # FIND NEAREST CROP
    # ==========================================

    def find_nearest_crop(self, x, y, exclude_current=False):

        available = [
            crop
            for crop in self.crops
            if not (
                exclude_current
                and crop == (x, y)
            )
        ]

        if not available:
            return None

        return min(
            available,
            key=lambda crop: (
                abs(crop[0] - x) + abs(crop[1] - y),
                crop[0],
                crop[1]
            )
        )

    # ==========================================
    # FIND NEAREST WATER
    # ==========================================

    def find_nearest_water(self, x, y):

        if not self.water_sources:
            return None

        return min(
            self.water_sources,
            key=lambda water: (
                abs(water[0] - x) + abs(water[1] - y),
                water[0],
                water[1]
            )
        )

    # ==========================================
    # EXECUTE ONE WORLD TURN
    # ==========================================

    def step(self):

        self.turn += 1

        print(f"\n========== TURN {self.turn} ==========")

        for agent in self.agents:

            if not agent.alive:
                continue

            # ----------------------------------
            # RECORD NEEDS BEFORE DETERIORATION
            # ----------------------------------

            previous_need = agent.hunger + agent.thirst

            agent.hunger += 1
            agent.thirst += 1

            deterioration_reward = (
                previous_need
                - (agent.hunger + agent.thirst)
            )

            # ----------------------------------
            # CAPTURE PRE-ACTION INFORMATION
            # ----------------------------------

            observation = self.perception_system.observe(
                agent,
                self
            )
            # Capture environmental facts at the same moment
            # as the inhabitant's perception.

            current_position = (agent.x, agent.y)

            observation["environment_snapshot"] = {
                "position": current_position,
                "crop_present": current_position in self.crops,
                "water_present": current_position in self.water_sources
            }

            internal_state_before = (
                InternalState.from_inhabitant(agent).to_dict()
            )

            previous_state = agent.get_state(self)

            decision_need = agent.hunger + agent.thirst

            # ----------------------------------
            # COMPLETE PREVIOUS Q-LEARNING STEP
            # ----------------------------------

            next_actions = agent.get_available_actions(self)

            agent.complete_transition(
                previous_state,
                next_actions,
                deterioration_reward
            )

            # ----------------------------------
            # SELECT ACTION
            # ----------------------------------

            action, target = agent.choose_action(self)

            old_position = (agent.x, agent.y)
            old_hunger = agent.hunger
            old_thirst = agent.thirst
            old_food = agent.food

            outcome = "Action had no recorded effect"
            success = None

            # ----------------------------------
            # EXECUTE ACTION
            # ----------------------------------

            if action == "eat":

                if agent.food > 0:

                    agent.food -= 1

                    agent.hunger = max(
                        0,
                        agent.hunger - 6
                    )

                    self.food_action_counts[
                        agent.name
                    ]["eat"] += 1

                    success = agent.hunger < old_hunger
                    outcome = "Consumed food"

                else:
                    success = False
                    outcome = "Attempted to eat without food"

            elif action == "drink":

                if (agent.x, agent.y) in self.water_sources:

                    agent.thirst = max(
                        0,
                        agent.thirst - 6
                    )

                    self.drink_action_counts[
                        agent.name
                    ] += 1

                    success = agent.thirst < old_thirst
                    outcome = "Drank water"

                else:
                    success = False
                    outcome = "Attempted to drink away from water"

            elif action == "harvest":

                if (
                    (agent.x, agent.y) in self.crops
                    and agent.food < 2
                ):

                    self.crops.remove(
                        (agent.x, agent.y)
                    )

                    agent.food += 1

                    self.food_action_counts[
                        agent.name
                    ]["harvest"] += 1

                    success = agent.food > old_food
                    outcome = "Harvested a crop"

                else:
                    success = False
                    outcome = "Harvest unsuccessful"

            elif action == "move_up":

                if agent.y > 0:
                    agent.y -= 1

                success = (agent.x, agent.y) != old_position
                outcome = "Moved north" if success else "North boundary blocked movement"

            elif action == "move_down":

                if agent.y < self.height - 1:
                    agent.y += 1

                success = (agent.x, agent.y) != old_position
                outcome = "Moved south" if success else "South boundary blocked movement"

            elif action == "move_left":

                if agent.x > 0:
                    agent.x -= 1

                success = (agent.x, agent.y) != old_position
                outcome = "Moved west" if success else "West boundary blocked movement"

            elif action == "move_right":

                if agent.x < self.width - 1:
                    agent.x += 1

                success = (agent.x, agent.y) != old_position
                outcome = "Moved east" if success else "East boundary blocked movement"

            elif action == "wait":

                outcome = "Waited for one turn"

            # ----------------------------------
            # CALCULATE ACTION REWARD
            # ----------------------------------

            current_need = agent.hunger + agent.thirst

            action_reward = decision_need - current_need

            reward = previous_need - current_need

            # ----------------------------------
            # CHECK PERMANENT DEATH
            # ----------------------------------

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

            if died_this_turn:

                reward -= self.death_penalty

                outcome = f"Died from {agent.death_cause}"
                success = False

            # ----------------------------------
            # CAPTURE RESULTING INTERNAL STATE
            # ----------------------------------

            resulting_state = (
                InternalState.from_inhabitant(agent).to_dict()
            )

            # ----------------------------------
            # RECORD EPISODIC EXPERIENCE
            # ----------------------------------

            experience = agent.record_experience(
                turn=self.turn,
                observation=observation,
                internal_state_before=internal_state_before,
                action=action,
                resulting_state=resulting_state,
                outcome=outcome,
                reward=reward,
                success=success
            )
            # ----------------------------------
            # EXTRACT AND LEARN FROM EVIDENCE
            # ----------------------------------

            learning_result = (
                agent.learn_from_recorded_experience(experience)
            )

            print(
                f"{agent.name} | "
                f"Evidence extracted: "
                f"{learning_result['evidence_count']} | "
                f"Knowledge records: {agent.knowledge.count()}"
            )

            # ----------------------------------
            # COMPLETE Q-LEARNING TRANSITION
            # ----------------------------------

            if died_this_turn:

                terminal_state = agent.get_state(self)

                terminal_reward = (
                    action_reward - self.death_penalty
                )

                agent.complete_terminal_transition(
                    previous_state,
                    action,
                    terminal_reward,
                    terminal_state
                )

            else:

                agent.store_transition(
                    previous_state,
                    action,
                    action_reward
                )

            # ----------------------------------
            # UPDATE EXISTING LEARNING
            # ----------------------------------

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
                f"Reward: {reward} | "
                f"Experience ID: {experience.experience_id}"
            )

        # ======================================
        # CROP REGENERATION
        # ======================================

        for _ in range(2):

            if len(self.crops) >= self.max_crops:
                break

            empty_positions = [
                (x, y)
                for x in range(self.width)
                for y in range(self.height)
                if (
                    (x, y) not in self.crops
                    and (x, y) not in self.water_sources
                )
            ]

            if empty_positions:

                new_crop = random.choice(empty_positions)

                self.crops.add(new_crop)

                print("A new crop has grown!")

        # ======================================
        # SAVE LEARNING
        # ======================================

        for agent in self.agents:
            agent.save_learning()

        # ======================================
        # SAVE WORLD
        # ======================================

        self.save_world()
