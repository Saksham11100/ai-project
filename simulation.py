from environment import HAZARD, MUD, HAZARD_DAMAGE

class Simulation:
    def __init__(self, env, john, t800, t1000, max_steps=200):
        self.env = env
        self.john = john
        self.t800 = t800
        self.t1000 = t1000
        self.agents = [john, t800, t1000]
        self.max_steps = max_steps
        self.step_count = 0
        self.result = None       
        self.events = []     
        self.history = [] 
        self.perceptions = []    
        self.decisions = []      
        self.prev_states = {a.name: a.state for a in self.agents} 
        self.stats = {
            "john_damage_taken": 0,
            "t800_damage_taken": 0,
            "t1000_damage_taken": 0,
            "t1000_john_hits": 0,
            "t800_t1000_fights": 0,
            "first_t1000_sighting": None,
            "first_t800_intervention": None,
            "hazard_damage_total": 0,
            "hazard_damage_john": 0,
            "hazard_damage_t800": 0,
            "hazard_damage_t1000": 0,
            "john_sprint_steps": 0,
            "mud_stuns_total": 0,
            "mud_stuns_john": 0,
        }
        self.last_snapshot = None
        self.stalled_steps = 0
              

    def other_positions(self, agent):
        return {a.pos for a in self.agents if a is not agent and a.alive}

    def is_finished(self):
        return self.result is not None

    def log(self, message):
        self.events.append(f"Step {self.step_count}: {message}")

    def step(self):
        """One step: perceive, decide, act (speed- and terrain-aware), then resolve."""
        self.step_count += 1
        self.record_perceptions()
        for agent in self.agents:
            agent.prepare_step(self)
            agent.move_budget += agent.speed
            actions = int(agent.move_budget)
            agent.move_budget -= actions
            for _ in range(actions):
                if not agent.alive:
                    break
                if agent.stunned > 0:
                    agent.stunned -= 1
                    continue
                before = agent.pos
                agent.update(self.env, self)
                if agent.pos != before and self.env.terrain.get(agent.pos) == MUD:
                    agent.stunned = 1
                    self.stats["mud_stuns_total"] += 1
                    if agent is self.john:
                        self.stats["mud_stuns_john"] += 1
        self.apply_hazards()
        self.resolve_interactions()
        self.check_termination()
        self.record_decisions()
        self.history.append([self.step_count] + [
            value for a in self.agents for value in (a.x, a.y, a.state, a.health)
        ] + [round(self.john.stamina, 1), int(self.john.sprinting)])

    def record_perceptions(self):
        """Record who could see whom, and the gaps, before anyone acts this step."""
        j, g, t = self.john, self.t800, self.t1000
        self.perceptions.append([
            self.step_count,
            int(j.can_see(t)), int(t.can_see(j)), int(g.can_see(t)),
            j.distance_to(t), g.distance_to(j),
        ])

    def record_decisions(self):
        """Log each behaviour change with the situation that preceded it."""
        gap = self.john.distance_to(self.t1000)
        for a in self.agents:
            if a.state != self.prev_states[a.name]:
                self.decisions.append([self.step_count, a.name, self.prev_states[a.name],
                                       a.state, gap, self.john.health,
                                       round(self.john.stamina, 1)])
                self.prev_states[a.name] = a.state

    def apply_hazards(self):
        for agent in self.agents:
            if agent.alive and self.env.terrain.get(agent.pos) == HAZARD:
                agent.take_damage(HAZARD_DAMAGE)
                self.stats["hazard_damage_total"] += HAZARD_DAMAGE
                if agent is self.john:
                    self.stats["hazard_damage_john"] += HAZARD_DAMAGE
                if agent is self.t800:
                    self.stats["hazard_damage_t800"] += HAZARD_DAMAGE
                elif agent is self.t1000:
                    self.stats["hazard_damage_t1000"] += HAZARD_DAMAGE
                self.log(f"{agent.name} burned by hazard (-{HAZARD_DAMAGE}), "
                         f"health {agent.health}")
        

    def resolve_interactions(self):
        john, t800, t1000 = self.john, self.t800, self.t1000

        if t1000.alive:
            if (john.alive and john.pos != self.env.safe_zone
                    and t1000.distance_to(john) == 1):
                john.take_damage(t1000.damage)
                self.stats["john_damage_taken"] += t1000.damage
                self.stats["t1000_john_hits"] += 1
                self.log(f"T-1000 hits John (-{t1000.damage}), John health {john.health}")

            if t800.alive and t1000.distance_to(t800) == 1:
                t1000.take_damage(t800.damage)
                self.stats["t1000_damage_taken"] += t800.damage
                self.stats["t800_t1000_fights"] += 1
                if self.stats["first_t800_intervention"] is None:
                    self.stats["first_t800_intervention"] = self.step_count
                self.log(f"T-800 hits T-1000 (-{t800.damage}), T-1000 health {t1000.health}")
                counter = t1000.damage // 2
                t800.take_damage(counter)
                self.stats["t800_damage_taken"] += counter
                self.log(f"T-1000 hits T-800 (-{counter}), T-800 health {t800.health}")

        if (self.stats["first_t1000_sighting"] is None and t1000.alive
                and t1000.can_see(john)):
            self.stats["first_t1000_sighting"] = self.step_count

    def check_termination(self):
        snapshot = tuple((a.pos, a.health) for a in self.agents if a.alive)
        if snapshot == self.last_snapshot:
            self.stalled_steps += 1
        else:
            self.stalled_steps = 0
        self.last_snapshot = snapshot

        if not self.john.alive:
            self.result = "JOHN_ELIMINATED"
        elif self.john.pos == self.env.safe_zone:
            self.result = "JOHN_SAFE"
        elif not self.t1000.alive:
            self.result = "T1000_ELIMINATED"
        elif self.stalled_steps >= 10:
            self.result = "STALEMATE"
        elif self.step_count >= self.max_steps:
            self.result = "TIME_LIMIT"

    