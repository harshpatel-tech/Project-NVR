
from collections import Counter
from world import World


# ==========================================
# PROJECT NVR v0.9
# ISOLATED SURVIVAL VALIDATION
# ==========================================

# Create a fresh world in a separate save directory
world = World(save_dir="v0.9_60_turn_validation")

# Do not restore an old world or old Q-tables.
# All five inhabitants start with fresh learning.


# ==========================================
# RUN SIMULATION
# ==========================================

print("\n========== PROJECT NVR v0.9 ==========")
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
