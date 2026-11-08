
from collections import Counter
from world import World


# Create and restore the world
world = World()
world.load_world()


# Restore each inhabitant's learned knowledge
for agent in world.agents:
    agent.load_learning()


# Recover missed turns while the program was closed
if world.missed_turns > 0:
    print("\n========== OFFLINE PROGRESSION ==========")

    for _ in range(world.missed_turns):
        world.step()

# Run the normal simulation
print("\n========== ACTIVE SIMULATION ==========")

for _ in range(100):
    world.step()


# Display Q-table information
print("\n========== LEARNING STATES ==========")

for agent in world.agents:
    print(
        f"{agent.name}: "
        f"{len(agent.q_table)} Q-table states"
    )


# Display action summary
print("\n========== ACTION SUMMARY ==========")

for agent in world.agents:
    action_counts = Counter(
        experience.split(": ", 1)[1]
        for experience in agent.memory
    )

    print(f"\n{agent.name}: {dict(action_counts)}")


# Display learning summary
print("\n========== LEARNING SUMMARY ==========")

for agent in world.agents:
    print(
        f"{agent.name}: "
        f"Total Reward = {agent.total_reward}, "
        f"Experiences = {agent.experiences}"
    )


# Display final survival status
print("\n========== FINAL SURVIVAL STATUS ==========")

for agent in world.agents:
    print(
        f"{agent.name} | "
        f"Position: ({agent.x}, {agent.y}) | "
        f"Hunger: {agent.hunger} | "
        f"Thirst: {agent.thirst} | "
        f"Food: {agent.food}"
    )


# Display individual memories
print("\n========== INHABITANT MEMORIES ==========")

for agent in world.agents:
    print(f"\nMemory of {agent.name}:")

    for experience in agent.show_memory():
        print(experience)


# Display Q-tables
print("\n========== Q-TABLES ==========")

for agent in world.agents:
    print(f"\nQ-Table of {agent.name}:")

    for state, actions in agent.q_table.items():
        print(state, actions)

print("\n========== WORLD RESOURCE STATUS ==========")

print(f"Total crops: {len(world.crops)}")
print(f"Maximum crops: {world.max_crops}")
