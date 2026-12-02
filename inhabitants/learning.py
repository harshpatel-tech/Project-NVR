
# ==========================================
# PROJECT NVR v0.13
# LEARNING SYSTEM
# WITH EVIDENCE PROVENANCE SUPPORT
# ==========================================


class LearningSystem:

    def __init__(self, knowledge_base):
        self.knowledge_base = knowledge_base

    def learn_from_experience(self, experience, evidence):
        """
        Process explicitly supplied evidence.

        Supports both:
        1. Original evidence without provenance.
        2. New evidence containing provenance.

        The system does not independently infer evidence.
        """

        if not hasattr(experience, "experience_id"):
            raise ValueError(
                "Invalid experience: missing experience ID"
            )

        if not isinstance(evidence, list):
            raise TypeError(
                "Evidence must be provided as a list"
            )

        experience_id = experience.experience_id
        updated_records = []

        for item in evidence:

            if not isinstance(item, dict):
                raise TypeError(
                    "Each evidence item must be a dictionary"
                )

            required_fields = {
                "subject",
                "attribute",
                "value"
            }

            if not required_fields.issubset(item):
                raise ValueError(
                    "Evidence must contain subject, attribute, and value"
                )

            # ----------------------------------
            # OPTIONAL PROVENANCE
            # ----------------------------------

            provenance_fields = {
                "source",
                "evidence_type",
                "turn"
            }

            provenance = None

            # Forward provenance only when all
            # required provenance fields exist.
            if provenance_fields.issubset(item):
                provenance = {
                    "source": item["source"],
                    "evidence_type": item["evidence_type"],
                    "turn": item["turn"]
                }

            # ----------------------------------
            # STORE EVIDENCE
            # ----------------------------------

            record = self.knowledge_base.observe(
                subject=item["subject"],
                attribute=item["attribute"],
                value=item["value"],
                experience_id=experience_id,
                provenance=provenance
            )

            updated_records.append(record)

        return updated_records
