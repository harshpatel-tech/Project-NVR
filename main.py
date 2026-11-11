
import random
from collections import Counter

from world import World


# ==========================================
# PROJECT NVR v0.12
# LEARNING PIPELINE VALIDATION
# ==========================================

# Fixed seed for reproducibility.
RANDOM_SEED = 42
random.seed(RANDOM_SEED)

# Create a completely fresh experiment.
# Do not restore v0.11 or any previous learning data.

world = World(
    save_dir="v0.12_learning_pipeline_validation",
    observation_mode="directional_grouped",
    restore=False
)


# ==========================================
# RUN SIMULATION
# ==========================================

print("\n========== PROJECT NVR v0.12 ==========")

print("Fresh learning pipeline validation")
print("Five independent inhabitants")
print("Immediate Q-learning updates")
print("Random experience replay")

print(f"Random seed: {RANDOM_SEED}")

print("\n========== ACTIVE SIMULATION ==========")

for _ in range(100):
    world.step()


# ==========================================
# LEARNING SUMMARY
# ==========================================

print("\n========== LEARNING SUMMARY ==========")

for agent in world.agents:

    print(
        f"{agent.name} | "
        f"Q-table states: {len(agent.q_table)} | "
        f"Experiences: {agent.experiences} | "
        f"Replay records: {len(agent.replay_buffer)} | "
        f"Total reward: {agent.total_reward}"
    )


# ==========================================
# ACTION SUMMARY
# ==========================================

print("\n========== ACTION SUMMARY ==========")

for agent in world.agents:

    action_counts = Counter(
        experience.split(": ", 1)[1]
        for experience in agent.memory
    )

    print(f"\n{agent.name}: {dict(action_counts)}")


# ==========================================
# FOOD ACTION SUMMARY
# ==========================================

print("\n========== FOOD ACTION SUMMARY ==========")

for agent in world.agents:

    food_counts = world.food_action_counts[agent.name]

    print(
        f"{agent.name} | "
        f"Harvests: {food_counts['harvest']} | "
        f"Eats: {food_counts['eat']}"
    )


# ==========================================
# WATER ACTION SUMMARY
# ==========================================

print("\n========== WATER ACTION SUMMARY ==========")

for agent in world.agents:

    print(
        f"{agent.name} | "
        f"Drinks: {world.drink_action_counts[agent.name]}"
    )


# ==========================================
# RESOURCE Q-VALUE ANALYSIS
# ==========================================

print("\n========== RESOURCE Q-VALUE ANALYSIS ==========")

for agent in world.agents:

    print(f"\n{agent.name}:")

    for action in ["harvest", "eat", "drink"]:

        values = [
            state_actions[action]
            for state_actions in agent.q_table.values()
            if action in state_actions
        ]

        changed_values = [
            value
            for value in values
            if value != 0
        ]

        print(
            f"{action} | "
            f"Stored states: {len(values)} | "
            f"Changed values: {len(changed_values)} | "
            f"Actual values: "
            f"{[round(v, 3) for v in changed_values]}"
        )


# ==========================================
# FINAL SURVIVAL STATUS
# ==========================================

print("\n========== FINAL SURVIVAL STATUS ==========")

for agent in world.agents:

    print(
        f"{agent.name} | "
        f"Alive: {agent.alive} | "
        f"Death cause: {agent.death_cause} | "
        f"Death turn: {agent.death_turn} | "
        f"Position: ({agent.x}, {agent.y}) | "
        f"Hunger: {agent.hunger} | "
        f"Thirst: {agent.thirst} | "
        f"Food: {agent.food}"
    )


# ==========================================
# WORLD RESOURCE STATUS
# ==========================================

print("\n========== WORLD RESOURCE STATUS ==========")

print(f"Total crops: {len(world.crops)}")
print(f"Maximum crops: {world.max_crops}")

print(f"Water sources: {len(world.water_sources)}")


# ==========================================
# INHABITANT MEMORIES
# ==========================================

print("\n========== INHABITANT MEMORIES ==========")

for agent in world.agents:

    print(f"\nMemory of {agent.name}:")

    for experience in agent.show_memory():
        print(experience)


print("\n========== v0.12 VALIDATION RUN COMPLETE ==========")
