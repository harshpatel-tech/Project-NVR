
# ==========================================
# PROJECT NVR v0.13
# EVIDENCE EXTRACTION SYSTEM
# WITH EVIDENCE PROVENANCE
# ==========================================


class EvidenceExtractor:

    def extract(self, experience, world=None):
        """
        Extract evidence from a recorded experience.

        Evidence sources:
        1. Recorded perception
        2. Environmental snapshot
        3. Recorded action outcome

        Each evidence item retains its origin
        and the experience that produced it.

        The extractor does not prescribe beliefs
        or decisions.
        """

        if not hasattr(experience, "experience_id"):
            raise ValueError(
                "Invalid experience: missing experience ID"
            )

        if not isinstance(experience.observation, dict):
            raise TypeError(
                "Experience observation must be a dictionary"
            )

        observation = experience.observation
        evidence = []

        def create_evidence(
            subject,
            attribute,
            value,
            source,
            evidence_type
        ):
            evidence.append({
                "subject": subject,
                "attribute": attribute,
                "value": value,
                "source": source,
                "evidence_type": evidence_type,
                "experience_id": experience.experience_id,
                "turn": experience.turn
            })

        # --------------------------------------
        # 1. RECORDED PERCEPTION
        # --------------------------------------

        position = observation.get("position")

        if (
            isinstance(position, (tuple, list))
            and len(position) == 2
        ):
            subject = (
                f"location_{position[0]}_{position[1]}"
            )

            for attribute in (
                "crop_distance",
                "water_distance",
                "crop_direction",
                "water_direction"
            ):
                if attribute in observation:
                    create_evidence(
                        subject=subject,
                        attribute=f"perceived_{attribute}",
                        value=str(observation[attribute]),
                        source="recorded_perception",
                        evidence_type="direct_observation"
                    )

            for attribute in ("hunger", "thirst"):
                if attribute in observation:
                    create_evidence(
                        subject="self",
                        attribute=f"perceived_{attribute}",
                        value=str(observation[attribute]),
                        source="recorded_perception",
                        evidence_type="direct_observation"
                    )

        # --------------------------------------
        # 2. ENVIRONMENTAL SNAPSHOT
        # --------------------------------------

        snapshot = observation.get(
            "environment_snapshot"
        )

        if isinstance(snapshot, dict):

            snapshot_position = snapshot.get("position")

            if (
                isinstance(snapshot_position, (tuple, list))
                and len(snapshot_position) == 2
            ):
                subject = (
                    f"location_{snapshot_position[0]}_"
                    f"{snapshot_position[1]}"
                )

                for attribute in (
                    "crop_present",
                    "water_present"
                ):
                    if attribute in snapshot:
                        value = snapshot[attribute]

                        if not isinstance(value, bool):
                            raise TypeError(
                                f"{attribute} must be a boolean"
                            )

                        create_evidence(
                            subject=subject,
                            attribute=attribute,
                            value=value,
                            source="environment_snapshot",
                            evidence_type="direct_observation"
                        )

        # --------------------------------------
        # 3. RECORDED ACTION OUTCOME
        # --------------------------------------

        if experience.success is not None:
            create_evidence(
                subject="self",
                attribute=(
                    f"action_{experience.action}_success"
                ),
                value=bool(experience.success),
                source="recorded_action_outcome",
                evidence_type="direct_observation"
            )

        return evidence
