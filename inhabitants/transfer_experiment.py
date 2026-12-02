from inhabitants.internal_state import InternalState


class TransferExperimentRecorder:

    def __init__(self):
        self.records = []

    def record_experiment(
        self,
        source_name,
        destination_name,
        mode,
        source_before,
        destination_before,
        source_after,
        destination_after,
        verification
    ):
        """
        Record an experiment using previously captured snapshots.

        This method does not perform a transfer or modify inhabitants.
        """

        if not isinstance(source_name, str) or not source_name:
            raise ValueError("Source name must be a non-empty string")

        if not isinstance(destination_name, str) or not destination_name:
            raise ValueError("Destination name must be a non-empty string")

        if source_name == destination_name:
            raise ValueError("Source and destination must be different")

        if mode not in ("copy", "move"):
            raise ValueError("Mode must be 'copy' or 'move'")

        snapshots = {
            "source_before": source_before,
            "destination_before": destination_before,
            "source_after": source_after,
            "destination_after": destination_after
        }

        for name, snapshot in snapshots.items():
            if not isinstance(snapshot, InternalState):
                raise TypeError(
                    f"{name} must be an InternalState object"
                )

        if not isinstance(verification, bool):
            raise TypeError("Verification must be a boolean")

        source_before_data = source_before.to_dict()
        destination_before_data = destination_before.to_dict()
        source_after_data = source_after.to_dict()
        destination_after_data = destination_after.to_dict()

        source_changes = self._find_changes(
            source_before_data,
            source_after_data
        )

        destination_changes = self._find_changes(
            destination_before_data,
            destination_after_data
        )

        record = {
            "record_id": len(self.records) + 1,
            "source": source_name,
            "destination": destination_name,
            "mode": mode,
            "source_before": source_before_data,
            "destination_before": destination_before_data,
            "source_after": source_after_data,
            "destination_after": destination_after_data,
            "source_changed_fields": source_changes,
            "destination_changed_fields": destination_changes,
            "verification": verification
        }

        self.records.append(record)

        return record

    @staticmethod
    def _find_changes(before, after):
        """Return fields whose values changed between two snapshots."""

        return {
            field: {
                "before": before[field],
                "after": after[field]
            }
            for field in before
            if before[field] != after[field]
        }

    def get_all_records(self):
        return list(self.records)

    def get_recent_records(self, limit=5):
        if not isinstance(limit, int) or limit < 0:
            raise ValueError("Limit must be a non-negative integer")

        if limit == 0:
            return []

        return self.records[-limit:]

    def count(self):
        return len(self.records)

    def clear(self):
        self.records.clear()