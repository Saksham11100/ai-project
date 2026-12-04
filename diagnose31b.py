from environment import Environment
from agents import Agent, JohnConnor, T800, T1000
from pathfinding import distance_map
from simulation import Simulation
from main import place_agent

Agent.terrain_aware = False
JohnConnor.smart_flee = True
env = Environment(seed=31, terrain=False)
occupied = set()
john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
t1000.speed = 1.25
sim = Simulation(env, john, t800, t1000, max_steps=200)

for step in range(1, 9):
    if john.can_see(t1000):
        blocked = sim.other_positions(john)
        threat_map = distance_map(env, t1000.pos)
        safe_map = distance_map(env, env.safe_zone)
        print(f"\nStep {step}: John {john.pos}, T-1000 {t1000.pos}, T-800 {t800.pos}")
        options = [john.pos] + [n for n in env.neighbours(*john.pos) if n not in blocked]
        for cell in options:
            d_threat = min(threat_map.get(cell, 15), 15)
            d_safe = safe_map.get(cell, 40)
            exits = sum(1 for n in env.neighbours(*cell) if n not in blocked)
            guard = abs(cell[0] - t800.x) + abs(cell[1] - t800.y)
            score = 2.0 * d_threat - 1.0 * d_safe - (8 if exits <= 1 else 0) - 0.5 * guard
            print(f"  {cell}: threat={d_threat} safe={d_safe} exits={exits} "
                  f"guard={guard} score={score:.1f}")
    sim.step()