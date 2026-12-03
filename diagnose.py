from experiments import run_once
from environment import Environment
from agents import JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent

for seed in range(1, 21):
    try:
        result, steps, stats = run_once(seed)
    except RuntimeError:
        continue
    if result != "TIME_LIMIT":
        continue

    env = Environment(seed=seed)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
    t1000.speed = 1.25
    sim = Simulation(env, john, t800, t1000, max_steps=200)
    while not sim.is_finished():
        sim.step()
    print(f"seed {seed}: TIME_LIMIT")
    for a in sim.agents:
        print(f"  {a.name:<12} pos={a.pos} state={a.state} hp={a.health}")
    print(f"  John to safe zone: {abs(john.x - env.safe_zone[0]) + abs(john.y - env.safe_zone[1])} cells")