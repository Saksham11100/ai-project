from environment import Environment, WALL, SAFE
from agents import JohnConnor, T800, T1000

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
    agents = [john, t800, t1000]

    print_grid(env, agents)
    for a in agents:
        print(f"{a.name}: pos={a.pos}, health={a.health}, state={a.state}")

if __name__ == "__main__":
    main()