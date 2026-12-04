from environment import Environment, WALL
from agents import Agent, JohnConnor, T800, T1000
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

for _ in range(11):         
    sim.step()

print(f"After step 11: John {john.pos}, T-800 {t800.pos}, T-1000 {t1000.pos}\n")
for y in range(max(0, john.y - 2), min(env.height, john.y + 4)):
    row = ""
    for x in range(max(0, john.x - 5), min(env.width, john.x + 6)):
        symbol = next((a.symbol for a in sim.agents if a.pos == (x, y)), None)
        row += symbol or ("#" if env.grid[y][x] == WALL else ".")
    print(f"y={y:<2} {row}")