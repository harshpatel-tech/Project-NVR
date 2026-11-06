import random

class Agent:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y

        self.hunger = 0
        self.food = 0
        self.memory = []
        self.total_reward = 0
        self.experiences = 0
        self.q_table = {}
        self.learning_rate = 0.1
        self.discount_factor = 0.9
        self.epsilon = 0.2

    def remember(self, experience):
        self.memory.append(experience)

    def show_memory(self):
        return self.memory

    def get_state(self):
        if self.hunger >= 3:
            hunger_state = "high"
        else:
            hunger_state = "low"

        if self.food > 0:
            food_state = "available"
        else:
            food_state = "empty"

        return (hunger_state, food_state)

    def get_available_actions(self, world):
        actions = ["wait"]

        if self.food > 0:
            actions.append("eat")

        if (self.x, self.y) in world.crops and self.food < 2:
            actions.append("harvest")

        target = world.find_nearest_crop(
            self.x,
            self.y,
            exclude_current=(self.food >= 2)
        )

        if target:
            actions.append("move")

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

        state = self.get_state()

        actions = self.get_available_actions(world)

        action = self.choose_q_action(state, actions)

        if action == "eat" and self.food > 0:
            return "eat", None

        elif action == "harvest":
            if (self.x, self.y) in world.crops and self.food < 2:
                return "harvest", None

        elif action == "move":
            target = world.find_nearest_crop(
                self.x,
                self.y,
                exclude_current=(self.food >= 2)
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