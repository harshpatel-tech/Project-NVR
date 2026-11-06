
from world import World


world = World()

# Run the simulation
for _ in range(20):
    world.step()

print("\n========== LEARNING SUMMARY ==========")

for agent in world.agents:
    print(
        f"{agent.name}: "
        f"Total Reward = {agent.total_reward}, "
        f"Experiences = {agent.experiences}"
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
