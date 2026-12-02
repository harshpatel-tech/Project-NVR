
class DecisionSystem:

    def evaluate_options(self, state, actions, q_table):
        """
        Compare available actions using existing Q-values.

        This component analyses options only.
        The Agent remains responsible for choosing an action.
        """

        if not isinstance(actions, (list, tuple)):
            raise TypeError("Actions must be a list or tuple")

        if not isinstance(q_table, dict):
            raise TypeError("Q-table must be a dictionary")

        if not actions:
            return {
                "state": state,
                "options": [],
                "best_value": None,
                "best_actions": []
            }

        state_values = q_table.get(state, {})

        if not isinstance(state_values, dict):
            raise TypeError("State Q-values must be a dictionary")

        options = []

        for action in actions:
            value = state_values.get(action, 0.0)

            if not isinstance(value, (int, float)):
                raise TypeError(
                    f"Q-value for {action} must be numeric"
                )

            options.append({
                "action": action,
                "q_value": float(value)
            })

        best_value = max(
            option["q_value"] for option in options
        )

        best_actions = [
            option["action"]
            for option in options
            if option["q_value"] == best_value
        ]

        return {
            "state": state,
            "options": options,
            "best_value": best_value,
            "best_actions": best_actions
        }
