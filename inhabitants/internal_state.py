
from dataclasses import dataclass, asdict


@dataclass
class InternalState:
    """
    Structured representation of an inhabitant's
    existing internal survival condition.
    """

    hunger: int = 0
    thirst: int = 0
    food: int = 0

    alive: bool = True
    death_turn: int = None
    death_cause: str = None

    @classmethod
    def from_inhabitant(cls, inhabitant):
        """
        Capture the current internal condition of an inhabitant.
        """

        return cls(
            hunger=inhabitant.hunger,
            thirst=inhabitant.thirst,
            food=inhabitant.food,
            alive=inhabitant.alive,
            death_turn=inhabitant.death_turn,
            death_cause=inhabitant.death_cause
        )

    def apply_to(self, inhabitant):
        """
        Apply this internal condition to an inhabitant.

        This does not transfer memory, knowledge,
        Q-values, position, or world resources.
        """

        inhabitant.hunger = self.hunger
        inhabitant.thirst = self.thirst
        inhabitant.food = self.food

        inhabitant.alive = self.alive
        inhabitant.death_turn = self.death_turn
        inhabitant.death_cause = self.death_cause

    def to_dict(self):
        """
        Convert the internal state into a serializable dictionary.
        """

        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        """
        Reconstruct an internal state from a dictionary.
        """

        required_fields = {
            "hunger",
            "thirst",
            "food",
            "alive",
            "death_turn",
            "death_cause"
        }

        if not isinstance(data, dict):
            raise TypeError("Internal state data must be a dictionary")

        if not required_fields.issubset(data):
            raise ValueError("Internal state data is incomplete")

        return cls(
            hunger=data["hunger"],
            thirst=data["thirst"],
            food=data["food"],
            alive=data["alive"],
            death_turn=data["death_turn"],
            death_cause=data["death_cause"]
        )

    def copy(self):
        """
        Create an independent copy of this internal state.
        """

        return InternalState.from_dict(self.to_dict())
