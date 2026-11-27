class Simulation:
    def __init__(self, env, john, t800, t1000, max_steps=100):
        self.env = env
        self.john = john
        self.t800 = t800
        self.t1000 = t1000
        self.agents = [john, t800, t1000]
        self.max_steps = max_steps
        self.step_count = 0

    def other_positions(self, agent):
        return {a.pos for a in self.agents if a is not agent and a.alive}

    def is_finished(self):
        return self.john.state == "SAFE" or self.step_count >= self.max_steps

    def step(self):
        """One simulation step: every living agent perceives, decides and acts."""
        self.step_count += 1
        for agent in self.agents:
            if agent.alive:
                agent.update(self.env, self)