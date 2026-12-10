 Artificial Intelligence project
 Terminator 2 Multi-Agent Simulation
 A 2D grid-based multi-agent simulation inspired by Terminator 2: Judgment Day. A T-800 guardian protects John Connor from the T-1000, with each agent using AI techniques to make autonomous decisions.

 Agents: John Connor (J) - primary target, heads for the safe zone and evades threats T-800 (G) - guardian, follows and protects John, pursues the T-1000 T-1000 (T) - adversary, searches for and pursues John

 Development environment:
 Visual studio code
 Python 3.14
 
 Other tools:
 Git and Github
 Microsoft word

 How to run:
python main.py - runs one simulation (seed and settings are constants at the top of main.py) python visualiser.py - tkinter window with step controls, seed box and option toggles python test_simulation.py - runs the 31 unit tests

Project structure: main.py - entry point, builds the world, runs one simulation, saves logs environment.py - 20x20 grid, obstacles, safe zone, boundaries, hazard and mud terrain agents.py - Agent base class, JohnConnor, T800 and T1000 (finite state machines) pathfinding.py - BFS, weighted (Dijkstra) pathfinding and distance maps simulation.py - simulation loop, combat, hazards, termination, statistics, decision and perception logs logger.py - writes per-run CSV and summary logs to logs/ visualiser.py - tkinter visualisation with health and stamina bars test_simulation.py - unit tests (environment, pathfinding, collisions, termination, stamina, terrain) logs/ - output of main.py (steps, decisions, perceptions, summary)

Experiment scripts (each uses fixed seeds so results are reproducible): experiments.py - old flee vs smart flee hold-out comparison (seeds 21-70) sweep.py - weight sweep for John's flee scoring (seeds 1-70) paired.py, validate.py - paired comparison of flee rules and validation on fresh seeds sprint_experiment.py - John's sprint policies (none, always, close) health_experiment.py - health-driven (adaptive) sprint policy terrain_experiment.py - terrain ignored vs avoided vs no terrain prediction_experiment.py - T-1000 route prediction vs wandering search find_seeds.py, diagnose*.py, check_path.py, compare31.py - diagnostic scripts used to investigate failures

AI techniques:

Finite state machines for agent decision-making
Breadth-first search pathfinding around obstacles
Cost-weighted (Dijkstra) pathfinding for terrain avoidance
Utility-style scoring of candidate cells for John's fleeing
Interception positioning for the T-800
Perception based on vision range (John 5, T-800 7, T-1000 8)

Simulation step:

agents perceive and update state
agents choose and execute actions (speed and mud aware)
hazards are applied
combat and other interactions are resolved
termination is checked (John safe, John eliminated, T-1000 eliminated, stalemate, time limit)
decisions, perceptions and statistics are recorded

Development iterations (details and evidence in the report):

Collision fix: agents no longer swap or enter occupied cells
T-1000 speed advantage (1.25): scenario no longer trivial
T-800 intercepts instead of tail-chasing
Stalemate detection and T-1000 break-through behaviour
Hazard and mud terrain, with terrain-aware pathfinding
Smart flee (path-distance scoring, dead-end avoidance)
Weight sweep for smart flee (rejected: raising the safe-zone weight lowered escapes)
John stamina and sprint policies
Health-driven sprint policy (no measurable effect)
Terrain avoidance evaluation (avoidance reduced escapes)
T-1000 route prediction (no measurable effect)

By: Saksham Gurung(2506241)

