from collections import Counter
from world import World


world = World()

for agent in world.agents:
    agent.load_learning()

# Run the simulation
for _ in range(100):
    world.step()

for agent in world.agents:
    print(
        f"{agent.name}: "
        f"{len(agent.q_table)} Q-table states"
    )

for agent in world.agents:
    agent.save_learning()

print("\n========== ACTION SUMMARY ==========")

for agent in world.agents:
    action_counts = Counter(
        experience.split(": ", 1)[1]
        for experience in agent.memory
    )

    print(f"\n{agent.name}: {dict(action_counts)}")

print("\n========== LEARNING SUMMARY ==========")

for agent in world.agents:
    print(
        f"{agent.name}: "
        f"Total Reward = {agent.total_reward}, "
        f"Experiences = {agent.experiences}"
    )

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

print("\n========== Q-TABLES ==========")

for agent in world.agents:
    print(f"\nQ-Table of {agent.name}:")
    for state, actions in agent.q_table.items():
        print(state, actions)
