from copy import deepcopy

from inhabitants.internal_state import InternalState


class StateSnapshotSystem:

    def __init__(self):
        self.snapshots = {}
        self.next_snapshot_id = 1

    def create_snapshot(self, inhabitant):
        """Capture an inhabitant's current tracked internal state."""

        state = InternalState.from_inhabitant(inhabitant)

        snapshot = {
            "snapshot_id": self.next_snapshot_id,
            "inhabitant_name": inhabitant.name,
            "state": deepcopy(state.to_dict())
        }

        self.snapshots[self.next_snapshot_id] = deepcopy(snapshot)
        self.next_snapshot_id += 1

        return deepcopy(snapshot)

    def get_snapshot(self, snapshot_id):
        """Retrieve a saved snapshot without exposing stored data."""

        if snapshot_id not in self.snapshots:
            raise KeyError("Snapshot does not exist")

        return deepcopy(self.snapshots[snapshot_id])

    def restore_snapshot(self, snapshot_id, inhabitant):
        """Restore a saved snapshot onto an inhabitant."""

        snapshot = self.get_snapshot(snapshot_id)

        restored_state = InternalState.from_dict(snapshot["state"])
        restored_state.apply_to(inhabitant)

        return InternalState.from_inhabitant(inhabitant)

    def delete_snapshot(self, snapshot_id):
        """Delete a saved snapshot."""

        if snapshot_id not in self.snapshots:
            raise KeyError("Snapshot does not exist")

        del self.snapshots[snapshot_id]

    def count(self):
        return len(self.snapshots)

    def clear(self):
        self.snapshots.clear()