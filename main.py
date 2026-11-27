from environment import Environment, WALL, SAFE
from agents import JohnConnor, T800, T1000
from simulation import Simulation

def place_agent(agent_class, env, occupied):
    """Pick a free cell that no other agent is standing on."""
    while True:
        x, y = env.random_free_cell()
        if (x, y) not in occupied:
            occupied.add((x, y))
            return agent_class(x, y)

def print_grid(env, agents):
    for y in range(env.height):
        row = ""
        for x in range(env.width):
            symbol = next((a.symbol for a in agents if a.pos == (x, y)), None)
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
    env = Environment(seed=42)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied)
    t800 = place_agent(T800, env, occupied)
    t1000 = place_agent(T1000, env, occupied)

    sim = Simulation(env, john, t800, t1000, max_steps=100)
    print("Start:")
    print_grid(env, sim.agents)

    while not sim.is_finished():
        sim.step()
        print(f"\nStep {sim.step_count}: "
              f"John={john.state} {john.pos} | "
              f"T-800={t800.state} {t800.pos} | "
              f"T-1000={t1000.state} {t1000.pos}")
        if sim.step_count % 10 == 0:
            print_grid(env, sim.agents)

    print(f"\nFinished after {sim.step_count} steps. John is {john.state}.")

if __name__ == "__main__":
    main()