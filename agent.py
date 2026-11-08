import random
import pickle
import os

class Agent:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y

        self.hunger = 0
        self.thirst = 0
        self.food = 0
        self.memory = []
        self.total_reward = 0
        self.experiences = 0
        self.q_table = {}
        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.epsilon = 0.2

    def save_learning(self):
        filename = f"{self.name}_learning.pkl"

        agent_data = {
            "q_table": self.q_table,
            "memory": self.memory,
            "total_reward": self.total_reward,
            "experiences": self.experiences
        }

        with open(filename, "wb") as file:
            pickle.dump(agent_data, file)

    def load_learning(self):
        filename = f"{self.name}_learning.pkl"

        if os.path.exists(filename):
            with open(filename, "rb") as file:
                agent_data = pickle.load(file)

            # Check whether this is the new save format
            if "q_table" in agent_data:
                self.q_table = agent_data["q_table"]
                self.memory = agent_data["memory"]
                self.total_reward = agent_data["total_reward"]
                self.experiences = agent_data["experiences"]

            # Support older save files containing only Q-tables
            else:
                self.q_table = agent_data

            print(
                f"{self.name} restored "
                f"{len(self.q_table)} learned states, "
                f"{len(self.memory)} memories, "
                f"and {self.experiences} experiences."
            )

    def remember(self, experience):
        self.memory.append(experience)

    def show_memory(self):
        return self.memory

    def get_state(self, world):

        if self.hunger >= 3:
            hunger_state = "high"
        else:
            hunger_state = "low"

        if self.thirst >= 3:
            thirst_state = "high"
        else:
            thirst_state = "low"

        if self.food > 0:
            food_state = "available"
        else:
            food_state = "empty"

        crop_distance = self.observe_environment(world)
        water_distance = self.observe_water(world)

        return (
            hunger_state,
            thirst_state,
            food_state,
            crop_distance,
            water_distance
        )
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

    def get_available_actions(self, world):
        actions = ["wait"]

        if self.food > 0 and self.hunger >= 5:
            actions.append("eat")

        if (self.x, self.y) in world.crops and self.food < 2:
            actions.append("harvest")

        target = world.find_nearest_crop(
            self.x,
            self.y,
            exclude_current=True
        )

        if target is not None and self.food < 2:
            actions.append("move")

        if self.thirst >= 5 and (self.x, self.y) in world.water_sources:
            actions.append("drink")

        if self.thirst >= 5 and world.water_sources:
            if (self.x, self.y) not in world.water_sources:
                actions.append("move_to_water")
        return actions

    def choose_q_action(self, state, actions):
        if random.random() < self.epsilon:
            return random.choice(actions)

        if state not in self.q_table:
            self.q_table[state] = {}

        for action in actions:
            if action not in self.q_table[state]:
                self.q_table[state][action] = 0

        return max(actions, key=lambda action: self.q_table[state][action])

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
        future_value = max(self.q_table[next_state].values())

        new_value = old_value + self.learning_rate * (
                reward + self.discount_factor * future_value - old_value
        )

        self.q_table[state][action] = new_value

    def learn(self, reward):

        self.total_reward += reward
        self.experiences += 1

    def choose_action(self, world):

        state = self.get_state(world)
        actions = self.get_available_actions(world)

        action = self.choose_q_action(state, actions)

        # Immediate survival actions

        if self.thirst >= 5 and (self.x, self.y) in world.water_sources:
            action = "drink"

        elif self.hunger >= 5 and self.food > 0:
            action = "eat"

        elif self.hunger >= 5 and (self.x, self.y) in world.crops:
            action = "harvest"

        else:
            crop = world.find_nearest_crop(self.x, self.y)
            water = world.find_nearest_water(self.x, self.y)

            crop_distance = float("inf")
            water_distance = float("inf")

            if crop is not None:
                crop_distance = abs(self.x - crop[0]) + abs(self.y - crop[1])

            if water is not None:
                water_distance = abs(self.x - water[0]) + abs(self.y - water[1])

            hunger_urgency = self.hunger - crop_distance
            thirst_urgency = self.thirst - water_distance

            if self.thirst >= 5 and (
                    thirst_urgency > hunger_urgency
                    or (
                            thirst_urgency == hunger_urgency
                            and water_distance < crop_distance
                    )
            ):
                action = "move_to_water"

            elif self.hunger >= 5:
                if "harvest" in actions:
                    action = "harvest"
                elif "move" in actions:
                    action = "move"

        # Water movement

        if action == "move_to_water":

            nearest_water = world.find_nearest_water(self.x, self.y)

            if nearest_water is None:
                return "wait", None

            wx, wy = nearest_water

            new_x = self.x
            new_y = self.y

            if self.x < wx:
                new_x += 1
            elif self.x > wx:
                new_x -= 1
            elif self.y < wy:
                new_y += 1
            elif self.y > wy:
                new_y -= 1

            return "move_to_water", (new_x, new_y)

        # Action execution

        if action == "drink":
            return "drink", None

        if action == "eat" and self.food > 0:
            return "eat", None

        elif action == "harvest":
            if (self.x, self.y) in world.crops and self.food < 2:
                return "harvest", None

        elif action == "move":
            target = world.find_nearest_crop(
                self.x,
                self.y,
                exclude_current=True
            )

            if target:
                tx, ty = target
                new_x = self.x
                new_y = self.y

                if self.x < tx:
                    new_x += 1
                elif self.x > tx:
                    new_x -= 1
                elif self.y < ty:
                    new_y += 1
                elif self.y > ty:
                    new_y -= 1

                return "move", (new_x, new_y)

        return "wait", None