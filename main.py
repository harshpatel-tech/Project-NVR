
from world import World


world = World()

# Run the simulation
for _ in range(20):
    world.step()

# Display individual memories
print("\n========== INHABITANT MEMORIES ==========")

for agent in world.agents:
    print(f"\nMemory of {agent.name}:")

    for experience in agent.show_memory():
        print(experience)
