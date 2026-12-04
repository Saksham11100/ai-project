from collections import Counter
from environment import Environment
from agents import JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent
from agents import Agent, JohnConnor, T800, T1000


def run_once(seed, t1000_speed=1.25, terrain=False):
    env = Environment(seed=seed, terrain=terrain)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
    t1000.speed = t1000_speed
    sim = Simulation(env, john, t800, t1000, max_steps=200)
    while not sim.is_finished():
        sim.step()
    return sim.result, sim.step_count, sim.stats


def summarise(label, terrain):
    results = []
    for seed in range(1, 21):
        try:
            results.append(run_once(seed, terrain=terrain))
        except RuntimeError:
            pass
    n = len(results)
    counts = Counter(r for r, _, _ in results)
    avg = lambda f: sum(f(st, s) for _, s, st in results) / n
    print(f"{label:<26} runs={n} safe={counts['JOHN_SAFE']} caught={counts['JOHN_ELIMINATED']} "
          f"t1000_dead={counts['T1000_ELIMINATED']} stalemate={counts['STALEMATE']} "
          f"timeout={counts['TIME_LIMIT']} steps={avg(lambda st, s: s):.1f} "
          f"john_dmg={avg(lambda st, s: st['john_damage_taken']):.1f} "
          f"hazard_dmg={avg(lambda st, s: st['hazard_damage_total']):.1f}")
    
    print(f"{'':<26} hazard dmg by agent: "
          f"john={avg(lambda st, s: st['hazard_damage_john']):.1f} "
          f"t800={avg(lambda st, s: st['hazard_damage_t800']):.1f} "
          f"t1000={avg(lambda st, s: st['hazard_damage_t1000']):.1f}")


if __name__ == "__main__":
    Agent.terrain_aware = False
    JohnConnor.smart_flee = False
    summarise("A: no terrain", terrain=False)
    summarise("B: terrain, agents ignore", terrain=True)
    Agent.terrain_aware = True
    summarise("C: terrain, agents avoid", terrain=True)
    JohnConnor.smart_flee = True
    summarise("D: C + smart flee", terrain=True)
    Agent.terrain_aware = False
    summarise("E: no terrain + smart flee", terrain=False)