from environment import Environment
from agents import Agent, JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent

SEED = 31


def run(smart):
    Agent.terrain_aware = False
    JohnConnor.smart_flee = smart
    env = Environment(seed=SEED, terrain=False)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
    t1000.speed = 1.25
    sim = Simulation(env, john, t800, t1000, max_steps=200)
    while not sim.is_finished():
        sim.step()
    return sim


old, new = run(False), run(True)
print(f"old flee:   {old.result} after {old.step_count} steps")
print(f"smart flee: {new.result} after {new.step_count} steps")

for a, b in zip(old.history, new.history):
    if (a[1], a[2]) != (b[1], b[2]):
        print(f"\nJohn's paths first diverge at step {a[0]}: "
              f"old=({a[1]},{a[2]}) smart=({b[1]},{b[2]})")
        break

for name, sim in (("OLD FLEE", old), ("SMART FLEE", new)):
    print(f"\n{name}: last 12 steps")
    print("step | John pos state hp | T-800 pos state | T-1000 pos state")
    for r in sim.history[-12:]:
        print(f"{r[0]:>4} | ({r[1]},{r[2]}) {r[3]:<13} hp={r[4]:<3} | "
              f"({r[5]},{r[6]}) {r[7]:<13} | ({r[9]},{r[10]}) {r[11]}")