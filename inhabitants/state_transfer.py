from inhabitants.internal_state import InternalState


class StateTransferSystem:

    def transfer(self, source, destination, mode="copy"):
        """
        Transfer the tracked internal state from one inhabitant
        to another.

        Modes:
        - copy: Source keeps its state.
        - move: Source is reset after successful transfer.
        """

        if source is destination:
            raise ValueError("Source and destination must be different")

        if mode not in ("copy", "move"):
            raise ValueError("Mode must be 'copy' or 'move'")

        # Capture the source's current survival state.
        transferred_state = InternalState.from_inhabitant(source)

        # Apply the captured state to the destination.
        transferred_state.apply_to(destination)

        # In move mode, reset the source only after the
        # destination has received the state.
        if mode == "move":
            InternalState().apply_to(source)

        return self.verify(transferred_state, destination)

    def verify(self, expected_state, inhabitant):
        """
        Check whether an inhabitant currently has the
        expected tracked internal state.
        """

        if not isinstance(expected_state, InternalState):
            raise TypeError("Expected state must be an InternalState")

        actual_state = InternalState.from_inhabitant(inhabitant)

        return actual_state.to_dict() == expected_state.to_dict()