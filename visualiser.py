import tkinter as tk
from environment import Environment, WALL, SAFE
from agents import Agent, JohnConnor, T800, T1000
from simulation import Simulation
from main import place_agent

CELL = 30
AGENT_COLOURS = {"J": "#2e86de", "G": "#27ae60", "T": "#c0392b"}
WALL_COLOUR = "#2d3436"
SAFE_COLOUR = "#a3e4a1"
EMPTY_COLOUR = "#f5f6fa"
HAZARD_COLOUR = "#f39c12"
MUD_COLOUR = "#b08d57"


def build_simulation(seed, smart_flee, sprint_policy, terrain):
    Agent.terrain_aware = terrain
    JohnConnor.smart_flee = smart_flee
    JohnConnor.sprint_policy = sprint_policy
    JohnConnor.sprint_speed = 1.5
    JohnConnor.stamina_max = 5
    env = Environment(seed=seed, terrain=terrain)
    occupied = set()
    john = place_agent(JohnConnor, env, occupied, anchor=env.safe_zone, min_dist=20)
    t800 = place_agent(T800, env, occupied, anchor=john.pos, max_dist=6)
    t1000 = place_agent(T1000, env, occupied, anchor=john.pos, min_dist=6, max_dist=12)
    return Simulation(env, john, t800, t1000, max_steps=200)


class Visualiser:
    def __init__(self, root, seed=42):
        self.root = root
        self.running = False
        self.after_id = None
        self.delay = 200
        root.title("T2 AI Simulation")

        self.smart_var = tk.BooleanVar(value=True)
        self.terrain_var = tk.BooleanVar(value=False)
        self.policy_var = tk.StringVar(value="close")
        self.sim = build_simulation(seed, True, "close", False)

        width = self.sim.env.width * CELL
        height = self.sim.env.height * CELL
        self.canvas = tk.Canvas(root, width=width, height=height, bg=EMPTY_COLOUR)
        self.canvas.grid(row=0, column=0, columnspan=5)

        self.status = tk.Label(root, text="", font=("Consolas", 10),
                               justify="left", anchor="w")
        self.status.grid(row=1, column=0, columnspan=5, sticky="w")

        tk.Button(root, text="Start / Pause", command=self.toggle).grid(row=2, column=0)
        tk.Button(root, text="Step", command=self.step_once).grid(row=2, column=1)
        tk.Button(root, text="Reset", command=self.reset).grid(row=2, column=2)
        tk.Label(root, text="Seed:").grid(row=2, column=3)
        self.seed_entry = tk.Entry(root, width=6)
        self.seed_entry.insert(0, str(seed))
        self.seed_entry.grid(row=2, column=4)

        tk.Checkbutton(root, text="Smart flee", variable=self.smart_var).grid(row=3, column=0)
        tk.Checkbutton(root, text="Terrain", variable=self.terrain_var).grid(row=3, column=1)
        tk.Label(root, text="Sprint:").grid(row=3, column=3)
        tk.OptionMenu(root, self.policy_var, "none", "always", "close").grid(row=3, column=4)

        self.draw()

    def draw(self):
        sim = self.sim
        env = sim.env
        self.canvas.delete("all")

        for y in range(env.height):
            for x in range(env.width):
                x0, y0 = x * CELL, y * CELL
                cell = env.grid[y][x]
                colour = EMPTY_COLOUR
                if cell == WALL:
                    colour = WALL_COLOUR
                elif cell == SAFE:
                    colour = SAFE_COLOUR
                terr = env.terrain.get((x, y))
                if terr == "hazard":
                    colour = HAZARD_COLOUR
                elif terr == "mud":
                    colour = MUD_COLOUR
                self.canvas.create_rectangle(x0, y0, x0 + CELL, y0 + CELL,
                                             fill=colour, outline="#dcdde1")
                if cell == SAFE:
                    self.canvas.create_text(x0 + CELL / 2, y0 + CELL / 2,
                                            text="S", font=("Arial", 12, "bold"))

        for agent in sim.agents:
            if not agent.alive:
                continue
            x0, y0 = agent.x * CELL, agent.y * CELL
            outline, width = "black", 1
            if agent.symbol == "J" and agent.sprinting:
                outline, width = "#f1c40f", 3
            self.canvas.create_oval(x0 + 3, y0 + 10, x0 + CELL - 3, y0 + CELL - 2,
                                    fill=AGENT_COLOURS[agent.symbol],
                                    outline=outline, width=width)
            self.canvas.create_text(x0 + CELL / 2, y0 + 19, text=agent.symbol,
                                    fill="white", font=("Arial", 10, "bold"))
            # health bar
            frac = agent.health / agent.max_health
            self.canvas.create_rectangle(x0 + 3, y0 + 1, x0 + CELL - 3, y0 + 5,
                                         fill="#b2bec3", outline="")
            self.canvas.create_rectangle(x0 + 3, y0 + 1, x0 + 3 + (CELL - 6) * frac, y0 + 5,
                                         fill="#2ecc71" if frac > 0.4 else "#e74c3c",
                                         outline="")
            # stamina bar (John only)
            if agent.symbol == "J":
                sfrac = agent.stamina / JohnConnor.stamina_max
                self.canvas.create_rectangle(x0 + 3, y0 + 6, x0 + CELL - 3, y0 + 8,
                                             fill="#b2bec3", outline="")
                self.canvas.create_rectangle(x0 + 3, y0 + 6, x0 + 3 + (CELL - 6) * sfrac,
                                             y0 + 8, fill="#3498db", outline="")

        lines = [f"Step {sim.step_count}"]
        for a in sim.agents:
            lines.append(f"{a.name:<12} {a.state:<14} hp={a.health}")
        lines.append(f"John stamina {sim.john.stamina:.1f}/{JohnConnor.stamina_max:.0f}"
                     f"  sprinting={sim.john.sprinting}")
        if sim.result:
            lines.append(f"RESULT: {sim.result}")
        self.status.config(text="\n".join(lines))

    def step_once(self):
        if not self.sim.is_finished():
            self.sim.step()
            self.draw()

    def tick(self):
        if self.running and not self.sim.is_finished():
            self.step_once()
            self.after_id = self.root.after(self.delay, self.tick)
        else:
            self.running = False

    def toggle(self):
        if self.running:
            self.running = False
            if self.after_id:
                self.root.after_cancel(self.after_id)
        else:
            self.running = True
            self.tick()

    def reset(self):
        self.running = False
        if self.after_id:
            self.root.after_cancel(self.after_id)
        try:
            seed = int(self.seed_entry.get())
        except ValueError:
            seed = 42
        try:
            self.sim = build_simulation(seed, self.smart_var.get(),
                                        self.policy_var.get(), self.terrain_var.get())
        except RuntimeError:
            self.status.config(text="Spawn failed for this seed, try another.")
            return
        self.draw()


if __name__ == "__main__":
    root = tk.Tk()
    Visualiser(root, seed=42)
    root.mainloop()