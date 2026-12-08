from environment import Environment, WALL, SAFE
from agents import Agent, JohnConnor, T800, T1000
from simulation import Simulation
from logger import save_run_log

SEED = 42
SMART_FLEE = True
SPRINT_POLICY = "close"      
SPRINT_SPEED = 1.5
STAMINA_MAX = 5
USE_TERRAIN = False


def dist(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def place_agent(agent_class, env, occupied, anchor=None, min_dist=0, max_dist=999):
    """Place an agent on a free cell, optionally within a distance range of an anchor cell."""
    for _ in range(1000):
        x, y = env.random_free_cell()
        if (x, y) in occupied:
            continue
        if anchor is not None and not (min_dist <= dist((x, y), anchor) <= max_dist):
            continue
        occupied.add((x, y))
        return agent_class(x, y)
    raise RuntimeError("Could not find a valid starting cell")


def print_grid(env, agents):
    for y in range(env.height):
        row = ""
        for x in range(env.width):
            symbol = next((a.symbol for a in agents if a.pos == (x, y) and a.alive), None)
            if symbol:
                row += symbol
            elif env.grid[y][x] == WALL:
                row += "#"
            elif env.grid[y][x] == SAFE:
                row += "S"
            else:
                row += "."
        print(row)


def main():
    Agent.terrain_aware = USE_TERRAIN
    JohnConnor.smart_flee = SMART_FLEE
    JohnConnor.sprint_policy = SPRINT_POLICY
    JohnConnor.sprint_speed = SPRINT_SPEED
    JohnConnor.stamina_max = STAMINA_MAX

    env = Environment(seed=SEED, terrain=USE_TERRAIN)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)

    sim = Simulation(env, john, t800, t1000, max_steps=200)
    print(f"Config: seed={SEED} smart_flee={SMART_FLEE} sprint={SPRINT_POLICY} "
          f"speed={SPRINT_SPEED} stamina={STAMINA_MAX} terrain={USE_TERRAIN}")
    print("Start:")
    print_grid(env, sim.agents)

    while not sim.is_finished():
        sim.step()
        print(f"Step {sim.step_count}: "
              f"John={john.state} {john.pos} hp={john.health} stamina={john.stamina:.1f} | "
              f"T-800={t800.state} {t800.pos} hp={t800.health} | "
              f"T-1000={t1000.state} {t1000.pos} hp={t1000.health}")
        if sim.step_count % 20 == 0:
            print_grid(env, sim.agents)

    print("\nEvents:")
    for event in sim.events:
        print(" ", event)

    print(f"\nResult: {sim.result} after {sim.step_count} steps")
    print(f"John hp={john.health}, T-800 hp={t800.health}, T-1000 hp={t1000.health}")
    print_grid(env, sim.agents)

    paths = save_run_log(sim, SEED)
    print("\nLogs saved:", ", ".join(paths))


if __name__ == "__main__":
    main()