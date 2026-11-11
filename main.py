from collections import Counter
from world import World


# ==========================================
# PROJECT NVR v0.10
# ISOLATED SURVIVAL VALIDATION
# ==========================================

# Create a fresh world in a separate save directory
world = World(save_dir="v0.10_grouped_reward_timing_validation")

# Do not restore an old world or old Q-tables.
# All five inhabitants start with fresh learning.


# ==========================================
# RUN SIMULATION
# ==========================================

print("\n========== PROJECT NVR v0.10 ==========")
print("Fresh survival validation")
print("Five independent inhabitants")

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
# FOOD ACTION SUMMARY (v0.10)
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
# FOOD Q-VALUE ANALYSIS (v0.10)
# ==========================================

print("\n========== FOOD Q-VALUE ANALYSIS ==========")

for agent in world.agents:

    print(f"\n{agent.name}:")

    for action in ["harvest", "eat"]:

        values = [
            state_actions[action]
            for state_actions in agent.q_table.values()
            if action in state_actions
        ]

        changed_values = [
            value for value in values if value != 0
        ]

        print(
            f"{action} | "
            f"Stored states: {len(values)} | "
            f"Changed values: {len(changed_values)} | "
            f"Actual values: {[round(v, 3) for v in changed_values]}"
        )


# ==========================================
# SURVIVAL STATUS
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


print("\n========== VALIDATION RUN COMPLETE ==========")