
from agent import Agent

from inhabitants.episodic_memory import EpisodicMemory
from inhabitants.knowledge import KnowledgeBase
from inhabitants.learning import LearningSystem
from inhabitants.evidence_extractor import EvidenceExtractor


class Inhabitant(Agent):

    def __init__(
        self,
        name,
        x,
        y,
        save_dir=".",
        observation_mode="directional"
    ):
        super().__init__(
            name=name,
            x=x,
            y=y,
            save_dir=save_dir,
            observation_mode=observation_mode
        )

        # Each inhabitant has independent memory and knowledge.
        self.episodic_memory = EpisodicMemory()
        self.knowledge = KnowledgeBase()

        self.learning_system = LearningSystem(
            self.knowledge
        )

        self.evidence_extractor = EvidenceExtractor()

    # ==========================================
    # EPISODIC MEMORY
    # ==========================================

    def record_experience(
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
        return self.episodic_memory.record(
            turn=turn,
            observation=observation,
            internal_state_before=internal_state_before,
            action=action,
            resulting_state=resulting_state,
            outcome=outcome,
            reward=reward,
            success=success
        )

    def get_experience_history(self):
        return self.episodic_memory.get_all()

    # ==========================================
    # KNOWLEDGE BASE
    # ==========================================

    def record_knowledge(
        self,
        subject,
        attribute,
        value,
        experience_id
    ):
        return self.knowledge.observe(
            subject=subject,
            attribute=attribute,
            value=value,
            experience_id=experience_id
        )

    def get_knowledge(self, subject, attribute):
        return self.knowledge.get_supported_value(
            subject,
            attribute
        )

    # ==========================================
    # EVIDENCE-BASED LEARNING
    # ==========================================

    def learn_from_experience(self, experience, evidence):
        return self.learning_system.learn_from_experience(
            experience,
            evidence
        )

    def learn_from_recorded_experience(self, experience):
        """
        Extract evidence from a recorded experience
        and process it through the LearningSystem.
        """

        evidence = self.evidence_extractor.extract(
            experience
        )

        updated_records = self.learn_from_experience(
            experience,
            evidence
        )

        return {
            "experience_id": experience.experience_id,
            "evidence_count": len(evidence),
            "updated_records": updated_records
        }

    # ==========================================
    # SAVE LEARNING DATA
    # ==========================================

    def save_learning(self):

        # Save the original Agent learning data.
        super().save_learning()

        import os
        import pickle

        os.makedirs(self.save_dir, exist_ok=True)

        episodic_path = os.path.join(
            self.save_dir,
            f"{self.name}_episodic_memory.pkl"
        )

        knowledge_path = os.path.join(
            self.save_dir,
            f"{self.name}_knowledge_base.pkl"
        )

        with open(episodic_path, "wb") as file:
            pickle.dump(
                self.episodic_memory.to_dict(),
                file
            )

        with open(knowledge_path, "wb") as file:
            pickle.dump(
                self.knowledge.to_dict(),
                file
            )

    # ==========================================
    # LOAD LEARNING DATA
    # ==========================================

    def load_learning(self):

        import os
        import pickle

        # Restore the original Agent learning data.
        super().load_learning()

        episodic_path = os.path.join(
            self.save_dir,
            f"{self.name}_episodic_memory.pkl"
        )

        knowledge_path = os.path.join(
            self.save_dir,
            f"{self.name}_knowledge_base.pkl"
        )

        if os.path.exists(episodic_path):

            with open(episodic_path, "rb") as file:
                data = pickle.load(file)

            self.episodic_memory = EpisodicMemory.from_dict(
                data
            )

        if os.path.exists(knowledge_path):

            with open(knowledge_path, "rb") as file:
                data = pickle.load(file)

            self.knowledge = KnowledgeBase.from_dict(
                data
            )

        # Reconnect learning to the restored knowledge base.
        self.learning_system = LearningSystem(
            self.knowledge
        )

        self.evidence_extractor = EvidenceExtractor()
