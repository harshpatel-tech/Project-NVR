
class Agent:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y

        self.hunger = 0
        self.food = 0
        self.memory = []

    def remember(self, experience):
        self.memory.append(experience)

    def show_memory(self):
        return self.memory

    def choose_action(self, world):


        if self.hunger >= 3 and self.food > 0:
            return "eat", None

        # Collect crops if standing on them
        if (self.x, self.y) in world.crops and self.food < 2:
            return "harvest", None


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
