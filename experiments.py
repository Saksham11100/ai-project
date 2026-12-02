from collections import Counter
from environment import Environment
from agents import JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent


def run_once(seed, t1000_speed=1.0):
    env = Environment(seed=seed)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
    t1000.speed = t1000_speed
    sim = Simulation(env, john, t800, t1000, max_steps=200)
    while not sim.is_finished():
        sim.step()
    return sim.result, sim.step_count


if __name__ == "__main__":
    seeds = range(1, 21)
    for speed in (1.0, 1.25, 1.5, 2.0):
        results = []
        for seed in seeds:
            try:
                results.append(run_once(seed, speed))
            except RuntimeError:
                pass          
        counts = Counter(r for r, _ in results)
        avg = sum(s for _, s in results) / len(results) if results else 0
        print(f"T-1000 speed {speed:<5} runs={len(results):<3} "
              f"john_safe={counts['JOHN_SAFE']:<3} john_caught={counts['JOHN_ELIMINATED']:<3} "
              f"t1000_dead={counts['T1000_ELIMINATED']:<3} timeout={counts['TIME_LIMIT']:<3} "
              f"avg_steps={avg:.1f}")