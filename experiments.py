from collections import Counter
from environment import Environment
from agents import JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent


def run_once(seed, t1000_speed=1.25):
    env = Environment(seed=seed)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
    t1000.speed = t1000_speed
    sim = Simulation(env, john, t800, t1000, max_steps=200)
    while not sim.is_finished():
        sim.step()
    return sim.result, sim.step_count, sim.stats


if __name__ == "__main__":
    results = []
    for seed in range(1, 21):
        try:
            results.append(run_once(seed))
        except RuntimeError:
            pass
    counts = Counter(r for r, _, _ in results)
    avg_steps = sum(s for _, s, _ in results) / len(results)
    avg_john_dmg = sum(st["john_damage_taken"] for _, _, st in results) / len(results)
    avg_fights = sum(st["t800_t1000_fights"] for _, _, st in results) / len(results)
    print(f"runs={len(results)} john_safe={counts['JOHN_SAFE']} "
          f"john_caught={counts['JOHN_ELIMINATED']} t1000_dead={counts['T1000_ELIMINATED']} "
          f"stalemate={counts['STALEMATE']} timeout={counts['TIME_LIMIT']} "
          f"avg_steps={avg_steps:.1f} avg_john_damage={avg_john_dmg:.1f} avg_fights={avg_fights:.1f}")