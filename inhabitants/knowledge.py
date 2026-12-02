
from dataclasses import dataclass, field
from collections import Counter
from typing import Any
import uuid


# ==========================================
# PROJECT NVR v0.13
# DEVELOPMENTAL KNOWLEDGE SYSTEM
# WITH EVIDENCE PROVENANCE
# ==========================================


@dataclass
class KnowledgeRecord:
    """
    Stores evidence about one attribute of one subject.

    Retains:
    1. Aggregated evidence counts
    2. Experience IDs
    3. Individual evidence history and provenance
    """

    subject: str
    attribute: str

    evidence: Counter = field(default_factory=Counter)
    experience_ids: list = field(default_factory=list)
    evidence_history: list = field(default_factory=list)

    record_id: str = field(
        default_factory=lambda: uuid.uuid4().hex
    )

    def add_evidence(
        self,
        value: Any,
        experience_id: str,
        provenance: dict = None
    ):
        """
        Add one observation and retain its provenance.
        """

        if experience_id in self.experience_ids:
            return False

        self.evidence[value] += 1
        self.experience_ids.append(experience_id)

        entry = {
            "value": value,
            "experience_id": experience_id,
            "source": None,
            "evidence_type": None,
            "turn": None
        }

        if provenance is not None:
            entry.update(provenance)

        self.evidence_history.append(entry)

        return True

    @property
    def total_observations(self):
        return sum(self.evidence.values())

    def confidence(self, value: Any):
        """
        Returns the observed proportion for a particular value.

        This is an observed frequency, not a calibrated probability.
        """

        total = self.total_observations

        if total == 0:
            return 0.0

        return self.evidence[value] / total

    def most_supported_value(self):
        """
        Returns the most frequently observed value.

        Returns None if no evidence exists or if there is a tie.
        """

        if not self.evidence:
            return None

        highest_count = max(self.evidence.values())

        candidates = [
            value
            for value, count in self.evidence.items()
            if count == highest_count
        ]

        if len(candidates) > 1:
            return None

        return candidates[0]

    def to_dict(self):
        return {
            "record_id": self.record_id,
            "subject": self.subject,
            "attribute": self.attribute,
            "evidence": [
                {"value": value, "count": count}
                for value, count in self.evidence.items()
            ],
            "experience_ids": list(self.experience_ids),
            "evidence_history": [
                dict(entry)
                for entry in self.evidence_history
            ]
        }

    @classmethod
    def from_dict(cls, data):
        record = cls(
            subject=data["subject"],
            attribute=data["attribute"],
            record_id=data["record_id"]
        )

        for item in data.get("evidence", []):
            record.evidence[item["value"]] = item["count"]

        record.experience_ids = list(
            data.get("experience_ids", [])
        )

        # Restore individual provenance entries.
        record.evidence_history = [
            dict(entry)
            for entry in data.get("evidence_history", [])
        ]

        return record


class KnowledgeBase:
    """
    Stores an inhabitant's evidence-based knowledge.

    It does not prescribe beliefs or decisions.
    It records observations, their supporting evidence,
    and the provenance of each observation.
    """

    def __init__(self):
        self.records = {}

    # --------------------------------------
    # ADD OR UPDATE KNOWLEDGE
    # --------------------------------------

    def observe(
        self,
        subject,
        attribute,
        value,
        experience_id,
        provenance=None
    ):
        if not isinstance(subject, str) or not subject.strip():
            raise ValueError("Subject must be a non-empty string.")

        if not isinstance(attribute, str) or not attribute.strip():
            raise ValueError("Attribute must be a non-empty string.")

        if not isinstance(experience_id, str) or not experience_id.strip():
            raise ValueError("Experience ID must be a non-empty string.")

        if provenance is not None and not isinstance(provenance, dict):
            raise TypeError("Provenance must be a dictionary.")

        key = (subject, attribute)

        if key not in self.records:
            self.records[key] = KnowledgeRecord(
                subject=subject,
                attribute=attribute
            )

        record = self.records[key]

        # Prevent the same experience from being counted twice
        # for the same subject and attribute.
        record.add_evidence(
            value=value,
            experience_id=experience_id,
            provenance=provenance
        )

        return record

    # --------------------------------------
    # RETRIEVE KNOWLEDGE
    # --------------------------------------

    def get_record(self, subject, attribute):
        return self.records.get((subject, attribute))

    def get_supported_value(self, subject, attribute):
        record = self.get_record(subject, attribute)

        if record is None:
            return None

        return record.most_supported_value()

    def get_confidence(self, subject, attribute, value):
        record = self.get_record(subject, attribute)

        if record is None:
            return 0.0

        return record.confidence(value)

    def get_all_records(self):
        return list(self.records.values())

    def count(self):
        return len(self.records)

    # --------------------------------------
    # SERIALIZATION
    # --------------------------------------

    def to_dict(self):
        return {
            "records": [
                record.to_dict()
                for record in self.records.values()
            ]
        }

    @classmethod
    def from_dict(cls, data):
        knowledge = cls()

        for item in data.get("records", []):
            record = KnowledgeRecord.from_dict(item)

            key = (record.subject, record.attribute)
            knowledge.records[key] = record

        return knowledge

    def __len__(self):
        return self.count()
