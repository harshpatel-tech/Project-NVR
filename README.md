# Project NVR

An experimental artificial-world simulation exploring
autonomous agents, learning, identity and computational
state transfer.

## Current Version: v0.1

### v0.1 - Living World Foundation

- Created a 10x10 artificial environment.
- Introduced five independent inhabitants.
- Added basic hunger and food systems.
- Added crop collection and consumption.
- Implemented basic autonomous decision rules.
- Added time-based crop regeneration.

### Future Development

- Individual memory and learning.
- More advanced autonomous behaviour.
- Social interactions.
- Growing artificial society.
- Computational state transfer experiments.

## v0.2 - Individual Memory System

- Added individual memory storage for each inhabitant.
- Added a method to record experiences.
- Added a method to retrieve stored memories.
- Connected agent actions with memory recording.
- Added memory output for each inhabitant.

## Project NVR — Version 0.3
### Experience-Based Learning and Q-Learning

**Version:** v0.3  
**Status:** Completed and tested

### Overview
Version 0.3 introduces a basic Reinforcement Learning system using Q-Learning. The inhabitants can now evaluate actions based on rewards and gradually update their action preferences through experience.

### New Features

1. **Reward System**
   - Eating: +5 reward
   - Harvesting: +5 reward
   - Moving: +1 reward
   - Waiting: -1 reward

2. **Q-Table**
   - Each inhabitant maintains an individual Q-table.
   - Stores estimated values for actions in different situations.

3. **Exploration and Exploitation**
   - Uses epsilon-greedy action selection.
   - Allows inhabitants to explore new actions and use previously learned preferences.

4. **Q-Learning Algorithm**
   - Updates action values using rewards and future estimated rewards.
   - Learning rate: 0.1
   - Discount factor: 0.9
   - Exploration rate (epsilon): 0.2

5. **State Recognition**
   - Identifies hunger level.
   - Identifies food availability.

6. **Action Masking**
   - Filters actions based on what an inhabitant can currently perform.
   - Helps prevent impossible decisions.

### Experiment Results

- Five independent inhabitants simulated.
- 20 turns completed.
- 100 total individual experiences recorded.
- Individual reward totals and Q-tables displayed.

### Technologies Used
- Python
- Object-Oriented Programming
- Reinforcement Learning
- Tabular Q-Learning

### Important Research Note
This version demonstrates a basic computational learning mechanism. It does not demonstrate artificial consciousness, subjective experience, or human-like intelligence.

### Next Version — v0.4
**Environmental Awareness**

Planned improvements:
- Awareness of nearby crops and resources.
- Distance-based environmental perception.
- More meaningful state representations.
- Improved decision-making based on surroundings.
## Project NVR v0.4 — Environmental Awareness

**New features:**

- Added water sources to the simulation.
- Introduced thirst as a new survival requirement.
- Inhabitants can observe nearby water.
- Added `move_to_water` and `drink` actions.
- Drinking reduces thirst by 4 points.
- Drinking provides a reward of +5.
- Added thirst and water proximity to the Q-learning state.
- Added thirst information to simulation output.

**Testing results:**
- All five inhabitants successfully reached water.
- All five inhabitants performed the drink action.
- Thirst decreased after drinking.
- Q-tables recorded positive values for drinking.

**Research note:** This version demonstrates basic environmental perception and reward-based action selection. It does not demonstrate consciousness or human-like intelligence.

**Next milestone — v0.5:** Improve food-seeking behaviour and survival decisions.

## Project NVR v0.5 — Improved Survival Behaviour

### New Features
- Improved hunger-based eating decisions.
- Inhabitants prioritize survival needs based on hunger and thirst.
- Improved movement towards nearby crops and water sources.
- Crop growth increased to 2 new crops per turn.
- Hunger recovery increased from 4 to 6 when eating.
- Thirst recovery increased from 4 to 6 when drinking.
- Improved survival stability over longer simulations.

### Testing and Validation
- Conducted multiple 100-turn simulation runs.
- Tested survival behaviour across 5 independent inhabitants.
- Completed 4 repeated validation runs.
- All 20 agent-runs maintained relatively low hunger and thirst levels.
- Highest observed hunger: 6.
- Highest observed thirst: 5.

### Observations
- Inhabitants can repeatedly gather food and water.
- Survival behaviour is more stable than in v0.4.
- Some inhabitants frequently gather near water sources.
- Further experiments are needed to understand resource-seeking and movement patterns.

### Research Note
Project NVR currently uses a simplified environment and tabular Q-learning. These experiments demonstrate basic experience-based decision-making and resource management. They do not establish artificial consciousness or subjective experience.

## Project NVR v0.6 — Persistent Learning

### New Features
- Added persistent learning using Python's Pickle library.
- Each inhabitant saves its individual Q-table.
- Each inhabitant restores its previous Q-table when the simulation starts.
- Learning continues across multiple simulation sessions.
- Separate learning files are maintained for inhabitants A, B, C, D and E.

### Testing and Validation
Successfully tested persistence across simulation restarts.

| Inhabitant | Restored Q-table states |
|---|---:|
| A | 79 |
| B | 97 |
| C | 87 |
| D | 60 |
| E | 86 |

All five inhabitants successfully restored their saved Q-tables.

### Research Note
This milestone preserves learned action values across sessions. It does not yet preserve the complete world state, all individual memories, or demonstrate artificial consciousness.

### Libraries Used
- **Pickle:** Serializes and restores Python objects.
- **OS:** Checks whether saved learning files exist.

## Project NVR v0.7 — Persistent World State

### New Features
- Added automatic saving of each inhabitant's Q-table after every completed turn.
- Added world-state persistence using Python Pickle.
- Added automatic world-state restoration when the simulation starts.
- Preserved the current simulation turn.
- Preserved crop locations and water sources.
- Preserved individual agent positions.
- Preserved hunger, thirst and stored food.
- Implemented automatic world saving after every completed turn.
- Removed repetitive save confirmation messages from the terminal.

### Testing and Validation
- Successfully tested restoration across simulation restarts.
- Verified that the simulation continued from Turn 401 instead of restarting at Turn 1.
- Verified restoration of all five inhabitants' positions and survival conditions.
- Confirmed that automatic saving works during simulation execution.

### Research Note
This milestone preserves the computational and environmental state of the simulation. It does not demonstrate artificial consciousness or subjective experience.

### Libraries Used
- **Pickle:** Saves and restores Python objects.
- **OS:** Checks whether a saved world-state file exists.

## Project NVR v0.8 — Persistent Experiences & Offline Progression

### New Features

- **Persistent Experiences:** Each agent saves its action history, total reward, and experience count.
- **Persistent Learning:** Individual Q-tables are saved and restored.
- **Offline Progression:** The world calculates elapsed time while the program is closed.
- **Automatic Catch-up:** One minute offline corresponds to one missed simulation turn.
- **Resource Management:** Crop regeneration is limited to a maximum of 20 crops.
- **World Persistence:** Agent positions, hunger, thirst, food, crops, and water sources are restored.

### Testing

- Verified restoration of agent memories and learning.
- Verified persistence of rewards and experience counts.
- Verified offline progression after closing and reopening the program.
- Verified automatic execution of missed turns.
- Verified crop count never exceeds 20.

### Research Note

Offline progression reconstructs missed simulation turns when the program restarts. It does not mean the Python process continues running while closed.

The agents demonstrate learning through Q-learning and retain computational records of their experiences. This is not evidence of consciousness or subjective experience.


## v0.9 — Extended Survival Experiment

### Experiment configuration
- Five independent inhabitants (A–E).
- Hunger and thirst death thresholds increased from 30 to 60.
- Extended hunger and thirst state categories.
- Original Q-learning algorithm and reward system retained.
- No hardcoded survival instructions.

### Results
- A, B, C and E died on turn 60.
- D died on turn 64.
- D successfully discovered and used a water source.
- D performed 2 drinking actions, 3 harvesting actions and 3 eating actions.
- All inhabitants accumulated additional experiences.
- All five inhabitants developed larger Q-tables.

### Important observation
D's Q-value for drinking increased to 0.1 after its first successful drinking experience.

This demonstrates an immediate learning update following a successful action. It does not yet establish long-term survival strategies or consciousness.

### Research conclusion
Providing more opportunities for experience increased the number of learned states, but did not produce reliable survival.

Further investigation is needed to determine whether inhabitants can retain and reuse successful experiences.

### Limitations
- One stochastic experiment.
- No controlled multi-run statistical comparison.
- Survival behaviour has not yet been established.

## Project NVR v0.10 — Grouped Observation and Reward Timing Validation

### Experiment Configuration
- Five independent inhabitants (A–E).
- Fresh 10×10 artificial environment.
- Directional and grouped environmental observations.
- Hunger and thirst death thresholds: 60.
- Two water sources.
- Maximum crop capacity: 20.
- Crop regeneration: up to two crops per turn.
- Simulation configured for 100 turns.

### Learning Configuration
- Learning rate: 0.1.
- Discount factor: 0.9.
- Exploration rate (epsilon): 0.2.
- Individual Q-tables.
- Epsilon-greedy action selection.
- Pending-transition learning mechanism.

### New Features
- Introduced grouped distance observations for crops and water.
- Added directional awareness of nearby resources.
- Separated natural hunger and thirst deterioration from immediate action effects.
- Improved reward timing for pending learning transitions.
- Added harvesting and eating action tracking.
- Added terminal Q-learning updates when an inhabitant dies.

### Experiment Results
- All five inhabitants eventually died.
- Food gathering and consumption occurred, but survival remained inconsistent.
- Food-related Q-values were monitored to investigate learning.
- Diagnostic output showed future Q-values remaining at zero during observed food-learning updates.

### Research Observations
This milestone investigated reward attribution and the relationship between immediate actions and delayed survival consequences.

The transition mechanism separates the immediate effect of an action from natural deterioration occurring before the next decision.

However, reliable long-term survival was not achieved.

### Limitations
- Single stochastic experiment.
- No controlled multi-run statistical comparison.
- Food-related learning and resource-seeking require further investigation.
- Future Q-value propagation requires additional validation.
- No evidence of artificial consciousness or subjective experience.

### Next Milestone — v0.11
Investigate whether experience replay can improve learning and allow stored experiences to influence future action values more effectively.

## Project NVR v0.11 — Experience Replay and Learning Pipeline Validation

### Objective

The objective of v0.11 was to improve and validate the inhabitants' learning pipeline by introducing an experience replay mechanism.

This version builds upon the grouped observation and reward-timing work introduced in v0.10.

The experiment focused on checking whether inhabitants could learn from stored experiences and whether this improved their survival behaviour.

### Environment Configuration

- World size: 10 × 10
- Number of inhabitants: 5 (A, B, C, D, E)
- Initial crop locations: (2,2), (7,2), (2,7), (7,7), (5,5)
- Maximum crops: 20
- Water sources: (4,4), (8,8)
- Configured simulation duration: 100 turns
- Random seed: 42

### Survival System

Each inhabitant had:

- Hunger
- Thirst
- Food inventory
- Independent Q-table
- Individual learning experiences
- Independent decision-making

Survival rules:

- Hunger increases by 1 per turn.
- Thirst increases by 1 per turn.
- Eating reduces hunger by 6.
- Drinking reduces thirst by 6.
- An inhabitant dies permanently when hunger or thirst reaches 60.

Available actions:

- Wait
- Move up, down, left, or right
- Harvest
- Eat
- Drink

### Learning Configuration

The Q-learning system used the following parameters:

| Parameter | Value |
|---|---:|
| Learning rate | 0.1 |
| Discount factor | 0.9 |
| Exploration rate (epsilon) | 0.2 |
| Replay window | 20 |
| Maximum replay buffer | 1,000 |

### Major Implementation Changes

**1. Experience Replay**

Introduced a replay buffer to retain previous learning experiences.

This allows inhabitants to reuse stored experiences instead of relying exclusively on their most recent decisions.

**2. Q-value Update Pipeline**

Introduced a shared Q-value update mechanism through `_apply_q_update()`.

This provides a consistent way to update Q-values using stored experiences.

**3. Experience Recording**

Introduced `_record_experience()` to record learning experiences for later replay.

**4. Terminal Transition Handling**

Introduced `complete_terminal_transition()` to handle learning updates when an inhabitant dies.

The purpose was to ensure that the final experience is also considered during learning.

**5. Reward Timing**

Continued developing the reward-timing system

## Project NVR v0.12 — Learning Pipeline Validation

### Objective
Validate the integration of immediate Q-learning updates and random experience replay within the autonomous survival simulation.

### Environment Configuration
- World size: 10 × 10
- Inhabitants: 5 (A, B, C, D, E)
- Initial crops: 5
- Maximum crops: 20
- Crop regeneration: Up to 2 per turn
- Water sources: 2
- Simulation duration: 100 turns
- Random seed: 42
- Observation mode: Directional Grouped
- Death system: Permanent death

### Learning Configuration

| Parameter | Value |
|---|---:|
| Learning rate | 0.1 |
| Discount factor | 0.9 |
| Epsilon | 0.2 |
| Maximum replay buffer | 1,000 |
| Replay batch size | 4 |

### Experience Replay Implementation
Each new experience is:
1. Stored in the replay buffer.
2. Used for an immediate Q-learning update.
3. Followed by random sampling of up to four older experiences.
4. Used for additional Q-learning updates.

The replay buffer is limited to 1,000 experiences.

### Experimental Results

| Inhabitant | Q-table states | Experiences | Replay records |
|---|---:|---:|---:|
| A | 46 | 60 | 60 |
| B | 51 | 60 | 60 |
| C | 40 | 60 | 60 |
| D | 40 | 60 | 60 |
| E | 37 | 60 | 60 |

**Final survival results:**

| Inhabitant | Death cause | Death turn |
|---|---|---:|
| A | Thirst | 60 |
| B | Thirst | 60 |
| C | Thirst | 60 |
| D | Hunger | 60 |
| E | Thirst | 60 |

All five inhabitants permanently died on turn 60.

### Key Observations
- Immediate Q-learning updates were executed.
- Experience replay was integrated into the learning pipeline.
- Inhabitants discovered some food