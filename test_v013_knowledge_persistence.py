
from world_v013 import World

SAVE_DIR = "v0.13_persistence_test"


# ------------------------------------------
# HELPER: CAPTURE KNOWLEDGE DATA
# ------------------------------------------

def capture_knowledge(agent):
    return agent.knowledge.to_dict()


# ------------------------------------------
# PHASE 1: CREATE AND RUN WORLD
# ------------------------------------------

world = World(
    save_dir=SAVE_DIR,
    observation_mode="directional_grouped"
)

# Run the simulation for five turns.
for _ in range(5):
    world.step()

# Save world and inhabitant learning data.
world.save_world()

for agent in world.agents:
    agent.save_learning()


# ------------------------------------------
# PHASE 2: CAPTURE ORIGINAL DATA
# ------------------------------------------

print("\n========== BEFORE RESTORE ==========")

before = {}

for agent in world.agents:
    before[agent.name] = {
        "experiences": len(agent.get_experience_history()),
        "knowledge_records": agent.knowledge.count(),
        "knowledge": capture_knowledge(agent)
    }

    print(
        agent.name,
        before[agent.name]["experiences"],
        before[agent.name]["knowledge_records"]
    )


# ------------------------------------------
# PHASE 3: RESTORE WORLD
# ------------------------------------------

restored_world = World(
    save_dir=SAVE_DIR,
    observation_mode="directional_grouped",
    restore=True
)


# ------------------------------------------
# PHASE 4: VALIDATE RESTORED DATA
# ------------------------------------------

print("\n========== AFTER RESTORE ==========")

for agent in restored_world.agents:

    original_data = before[agent.name]
    original_knowledge = original_data["knowledge"]

    restored_knowledge = capture_knowledge(agent)

    print(
        agent.name,
        len(agent.get_experience_history()),
        agent.knowledge.count()
    )

    # --------------------------------------
    # CHECK 1: EXPERIENCE COUNT
    # --------------------------------------

    assert len(agent.get_experience_history()) == (
        original_data["experiences"]
    ), f"{agent.name}: Experience count mismatch"

    # --------------------------------------
    # CHECK 2: KNOWLEDGE RECORD COUNT
    # --------------------------------------

    assert agent.knowledge.count() == (
        original_data["knowledge_records"]
    ), f"{agent.name}: Knowledge record count mismatch"

    # --------------------------------------
    # CHECK 3: COMPLETE KNOWLEDGE DATA
    # --------------------------------------

    assert restored_knowledge == original_knowledge, (
        f"{agent.name}: Complete knowledge data mismatch"
    )

    # --------------------------------------
    # CHECK 4: RECORD LIST LENGTH
    # --------------------------------------

    original_records = original_knowledge["records"]
    restored_records = restored_knowledge["records"]

    assert len(original_records) == len(restored_records), (
        f"{agent.name}: Serialized record list length mismatch"
    )

    # --------------------------------------
    # CHECK 5: INDIVIDUAL RECORD CONTENT
    # --------------------------------------

    for original_record, restored_record in zip(
        original_records,
        restored_records
    ):

        # Check evidence history.
        assert (
            restored_record["evidence_history"]
            == original_record["evidence_history"]
        ), f"{agent.name}: Evidence history mismatch"

        # Check experience IDs.
        assert (
            restored_record["experience_ids"]
            == original_record["experience_ids"]
        ), f"{agent.name}: Experience IDs mismatch"

        # Check aggregate evidence.
        assert (
            restored_record["evidence"]
            == original_record["evidence"]
        ), f"{agent.name}: Aggregate evidence mismatch"

        # ----------------------------------
        # CHECK 6: PROVENANCE FIELDS
        # ----------------------------------

        for evidence in restored_record["evidence_history"]:

            assert "source" in evidence, (
                f"{agent.name}: Missing provenance source"
            )

            assert "evidence_type" in evidence, (
                f"{agent.name}: Missing evidence type"
            )

            assert "turn" in evidence, (
                f"{agent.name}: Missing evidence turn"
            )

            assert "experience_id" in evidence, (
                f"{agent.name}: Missing provenance experience ID"
            )


# ------------------------------------------
# FINAL RESULT
# ------------------------------------------

print("\n==========================================")
print("SUCCESS: ALL PERSISTENCE CHECKS PASSED")
print("==========================================")

print("Validated:")
print("- Episodic experience counts")
print("- Knowledge record counts")
print("- Complete serialized knowledge data")
print("- Evidence history")
print("- Experience IDs")
print("- Aggregate evidence")
print("- Provenance source")
print("- Evidence type")
print("- Evidence turn")
print("- Provenance experience IDs")
