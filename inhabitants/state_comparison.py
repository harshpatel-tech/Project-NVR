from inhabitants.internal_state import InternalState


class StateComparisonSystem:

    def compare(self, inhabitant_a, inhabitant_b):
        """
        Compare the tracked internal states of two inhabitants.

        Returns:
        - Both captured states
        - Differences between their fields
        - Whether their tracked states are identical
        """

        if inhabitant_a is inhabitant_b:
            raise ValueError("Cannot compare an inhabitant with itself")

        state_a = InternalState.from_inhabitant(inhabitant_a)
        state_b = InternalState.from_inhabitant(inhabitant_b)

        data_a = state_a.to_dict()
        data_b = state_b.to_dict()

        differences = {}

        for field in data_a:
            if data_a[field] != data_b[field]:
                differences[field] = {
                    "inhabitant_a": data_a[field],
                    "inhabitant_b": data_b[field]
                }

        return {
            "inhabitant_a": inhabitant_a.name,
            "inhabitant_b": inhabitant_b.name,
            "state_a": data_a,
            "state_b": data_b,
            "differences": differences,
            "identical": len(differences) == 0,
            "fields_compared": list(data_a.keys())
        }