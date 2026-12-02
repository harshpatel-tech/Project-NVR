
from world_v013 import World

world = World(
    save_dir="v0.13_knowledge_accumulation_test",
    observation_mode="directional_grouped"
)

# Run five turns.
for _ in range(5):
    world.step()

print("\n========== KNOWLEDGE ACCUMULATION ==========")

for agent in world.agents:
    print(f"\nInhabitant: {agent.name}")
    print("Experiences:", len(agent.get_experience_history()))
    print("Knowledge records:", agent.knowledge.count())

    for record in agent.knowledge.get_all_records():
        print(
            f"{record.subject} | "
            f"{record.attribute} | "
            f"Evidence: {dict(record.evidence)} | "
            f"Observations: {record.total_observations}"
        )
