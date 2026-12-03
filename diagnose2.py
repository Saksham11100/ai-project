from environment import Environment
from agents import JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent

for seed in (16, 17):
    env = Environment(seed=seed)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
    t1000.speed = 1.25
    sim = Simulation(env, john, t800, t1000, max_steps=200)
    while not sim.is_finished():
        sim.step()

    print(f"\nseed {seed}: {sim.result}")
    print("step | John pos state | T-800 pos state | T-1000 pos state")
    for row in sim.history[-12:]:
        step = row[0]
        j = f"({row[1]},{row[2]}) {row[3]}"
        g = f"({row[5]},{row[6]}) {row[7]}"
        t = f"({row[9]},{row[10]}) {row[11]}"
        print(f"{step:>4} | {j:<22} | {g:<22} | {t}")