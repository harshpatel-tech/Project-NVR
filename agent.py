import random
import pickle
import os


class Agent:

    def __init__(self, name, x, y, save_dir=".", observation_mode="directional"):

        self.save_dir = save_dir
        os.makedirs(self.save_dir, exist_ok=True)

        self.name = name
        self.observation_mode = observation_mode
        self.x = x
        self.y = y

        self.hunger = 0
        self.thirst = 0
        self.food = 0

        self.alive = True
        self.death_turn = None
        self.death_cause = None

        self.current_goal = None

        self.max_hunger = 60
        self.max_thirst = 60

        self.critical_hunger = 20
        self.critical_thirst = 20

        self.memory = []
        self.total_reward = 0
        self.experiences = 0

        self.q_table = {}

        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.epsilon = 0.2
        self.pending_transition = None

    # Save learning data

    def save_learning(self):

        filename = os.path.join(
            self.save_dir,
            f"{self.name}_learning.pkl"
        )

        agent_data = {
            "q_table": self.q_table,
            "memory": self.memory,
            "total_reward": self.total_reward,
            "experiences": self.experiences
        }

        with open(filename, "wb") as file:
            pickle.dump(agent_data, file)

    # Load learning data

    def load_learning(self):

        filename = os.path.join(
            self.save_dir,
            f"{self.name}_learning.pkl"
        )

        if os.path.exists(filename):

            with open(filename, "rb") as file:
                agent_data = pickle.load(file)

            if "q_table" in agent_data:

                self.q_table = agent_data["q_table"]
                self.memory = agent_data["memory"]
                self.total_reward = agent_data["total_reward"]
                self.experiences = agent_data["experiences"]

            else:
                self.q_table = agent_data

            print(
                f"{self.name} restored "
                f"{len(self.q_table)} learned states, "
                f"{len(self.memory)} memories, "
                f"and {self.experiences} experiences."
            )

    # Memory system

    def remember(self, experience):

        self.memory.append(experience)

    def show_memory(self):

        return self.memory

    # Categorize hunger and thirst

    def categorize_need(self, value):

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

    # Observe current state

    def get_state(self, world):

        hunger_state = self.categorize_need(self.hunger)

        thirst_state = self.categorize_need(self.thirst)

        food_state = self.food

        crop_distance = self.observe_environment(world)

        water_distance = self.observe_water(world)

        if self.observation_mode == "directional_grouped":
            crop_distance = self.categorize_distance(crop_distance)

            water_distance = self.categorize_distance(water_distance)

        nearest_crop = world.find_nearest_crop(
            self.x,
            self.y,
            exclude_current=False
        )

        nearest_water = world.find_nearest_water(
            self.x,
            self.y
        )

        crop_horizontal, crop_vertical = self.observe_direction(
            nearest_crop
        )

        water_horizontal, water_vertical = self.observe_direction(
            nearest_water
        )

        north_blocked = self.y == 0
        south_blocked = self.y == world.height - 1
        west_blocked = self.x == 0
        east_blocked = self.x == world.width - 1

        base_state = (
            hunger_state,
            thirst_state,
            food_state,
            crop_distance,
            water_distance,
            north_blocked,
            south_blocked,
            west_blocked,
            east_blocked
        )

        if self.observation_mode in ("directional", "directional_grouped"):

            return base_state + (
                crop_horizontal,
                crop_vertical,
                water_horizontal,
                water_vertical
            )

        return base_state

    # Observe nearest crop

    def observe_environment(self, world):

        target = world.find_nearest_crop(
            self.x,
            self.y,
            exclude_current=False
        )

        if target is None:
            return None

        tx, ty = target

        distance = abs(self.x - tx) + abs(self.y - ty)

        return distance

    def categorize_distance(self, distance):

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

    # Observe nearest water

    def observe_water(self, world):

        nearest_water = world.find_nearest_water(
            self.x,
            self.y
        )

        if nearest_water is None:
            return None

        wx, wy = nearest_water

        distance = abs(self.x - wx) + abs(self.y - wy)

        return distance

    # Observe resource direction

    def observe_direction(self, target):

        if target is None:
            return None, None

        tx, ty = target

        if tx > self.x:
            horizontal = "east"

        elif tx < self.x:
            horizontal = "west"

        else:
            horizontal = "same"

        if ty > self.y:
            vertical = "south"

        elif ty < self.y:
            vertical = "north"

        else:
            vertical = "same"

        return horizontal, vertical

    # Available actions

    def get_available_actions(self, world):

        actions = ["wait"]

        if self.food > 0:
            actions.append("eat")

        if (self.x, self.y) in world.crops and self.food < 2:
            actions.append("harvest")

        if (self.x, self.y) in world.water_sources:
            actions.append("drink")

        if self.y > 0:
            actions.append("move_up")

        if self.y < world.height - 1:
            actions.append("move_down")

        if self.x > 0:
            actions.append("move_left")

        if self.x < world.width - 1:
            actions.append("move_right")

        return actions

    # Q-learning action selection

    def choose_q_action(self, state, actions):

        if random.random() < self.epsilon:
            return random.choice(actions)

        if state not in self.q_table:
            self.q_table[state] = {}

        for action in actions:

            if action not in self.q_table[state]:
                self.q_table[state][action] = 0

        best_value = max(
            self.q_table[state][action]
            for action in actions
        )

        best_actions = [
            action for action in actions
            if self.q_table[state][action] == best_value
        ]

        return random.choice(best_actions)

    # Update Q-table

    def update_q_table(self, state, action, reward, next_state, actions):

        if state not in self.q_table:
            self.q_table[state] = {}

        if action not in self.q_table[state]:
            self.q_table[state][action] = 0

        if next_state not in self.q_table:
            self.q_table[next_state] = {}

        for next_action in actions:

            if next_action not in self.q_table[next_state]:
                self.q_table[next_state][next_action] = 0

        old_value = self.q_table[state][action]

        if actions:

            future_value = max(
                self.q_table[next_state][next_action]
                for next_action in actions
            )

        else:
            future_value = 0

        new_value = old_value + self.learning_rate * (
                reward
                + self.discount_factor * future_value
                - old_value
        )

        self.q_table[state][action] = new_value

        if action in ["harvest", "eat"]:
            print(
                f"Q-LEARNING | {self.name} | "
                f"Action: {action} | "
                f"Reward: {reward} | "
                f"Old Q: {old_value:.3f} | "
                f"Future Q: {future_value:.3f} | "
                f"New Q: {new_value:.3f}"
            )

    def store_transition(self, state, action, reward):

        self.pending_transition = {
            "state": state,
            "action": action,
            "reward": reward
        }

    def complete_transition(self, next_state, actions, deterioration_reward):
        if self.pending_transition is None:
            return

        transition = self.pending_transition

        learning_reward = (
                transition["reward"] + deterioration_reward
        )

        self.update_q_table(
            transition["state"],
            transition["action"],
            learning_reward,
            next_state,
            actions
        )

        self.pending_transition = None

    # Record learning experience

    def learn(self, reward):

        self.total_reward += reward
        self.experiences += 1

    # Main decision-making system

    def choose_action(self, world):

        state = self.get_state(world)

        actions = self.get_available_actions(world)

        return self.choose_q_action(state, actions), None