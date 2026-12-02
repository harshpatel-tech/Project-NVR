
from dataclasses import dataclass, field
from copy import deepcopy
from typing import Optional
import uuid


# ==========================================
# PROJECT NVR v0.13
# STRUCTURED EPISODIC MEMORY
# ==========================================


@dataclass
class Experience:
    """
    Represents one recorded experience in an inhabitant's life.
    """

    turn: int
    observation: dict
    internal_state_before: dict
    action: str
    resulting_state: dict
    outcome: dict
    reward: float
    success: Optional[bool] = None

    experience_id: str = field(
        default_factory=lambda: uuid.uuid4().hex
    )

    def __post_init__(self):
        if self.turn < 0:
            raise ValueError("Turn cannot be negative.")

        if not isinstance(self.action, str) or not self.action.strip():
            raise ValueError("Action must be a non-empty string.")

        if not isinstance(self.reward, (int, float)):
            raise TypeError("Reward must be numeric.")

        # Keep independent copies of the supplied information.
        self.observation = deepcopy(self.observation)
        self.internal_state_before = deepcopy(
            self.internal_state_before
        )
        self.resulting_state = deepcopy(self.resulting_state)
        self.outcome = deepcopy(self.outcome)

    def to_dict(self):
        """
        Convert the experience into a dictionary.
        Useful for saving, exporting and inspecting records.
        """
        return {
            "experience_id": self.experience_id,
            "turn": self.turn,
            "observation": deepcopy(self.observation),
            "internal_state_before": deepcopy(
                self.internal_state_before
            ),
            "action": self.action,
            "resulting_state": deepcopy(self.resulting_state),
            "outcome": deepcopy(self.outcome),
            "reward": self.reward,
            "success": self.success
        }

    @classmethod
    def from_dict(cls, data):
        """
        Reconstruct an experience from a dictionary.
        """
        return cls(
            turn=data["turn"],
            observation=data["observation"],
            internal_state_before=data["internal_state_before"],
            action=data["action"],
            resulting_state=data["resulting_state"],
            outcome=data["outcome"],
            reward=data["reward"],
            success=data.get("success"),
            experience_id=data["experience_id"]
        )


class EpisodicMemory:
    """
    Stores an inhabitant's individual experiences.

    This module records experiences.
    It does not decide what those experiences mean.
    """

    def __init__(self):
        self.experiences = []

    # --------------------------------------
    # RECORD AN EXPERIENCE
    # --------------------------------------

    def record(
        self,
        turn,
        observation,
        internal_state_before,
        action,
        resulting_state,
        outcome,
        reward,
        success=None
    ):
        experience = Experience(
            turn=turn,
            observation=observation,
            internal_state_before=internal_state_before,
            action=action,
            resulting_state=resulting_state,
            outcome=outcome,
            reward=reward,
            success=success
        )

        self.experiences.append(experience)

        return experience

    # --------------------------------------
    # RETRIEVE EXPERIENCES
    # --------------------------------------

    def get_all(self):
        return list(self.experiences)

    def get_recent(self, limit=10):
        if limit < 0:
            raise ValueError("Limit cannot be negative.")

        if limit == 0:
            return []

        return self.experiences[-limit:]

    def get_by_action(self, action):
        return [
            experience
            for experience in self.experiences
            if experience.action == action
        ]

    def get_by_turn(self, turn):
        return [
            experience
            for experience in self.experiences
            if experience.turn == turn
        ]

    # --------------------------------------
    # MEMORY INFORMATION
    # --------------------------------------

    def count(self):
        return len(self.experiences)

    def clear(self):
        self.experiences.clear()

    # --------------------------------------
    # SERIALIZATION
    # --------------------------------------

    def to_dict(self):
        return {
            "experiences": [
                experience.to_dict()
                for experience in self.experiences
            ]
        }

    @classmethod
    def from_dict(cls, data):
        memory = cls()

        memory.experiences = [
            Experience.from_dict(item)
            for item in data.get("experiences", [])
        ]

        return memory

    def __len__(self):
        return len(self.experiences)
