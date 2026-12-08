from pathfinding import bfs_path, weighted_path, distance_map


class Agent:
    terrain_aware = False

    def __init__(self, name, x, y, health, symbol):
        self.name = name
        self.x = x
        self.y = y
        self.health = health
        self.max_health = health
        self.symbol = symbol
        self.state = "IDLE"
        self.steps_taken = 0
        self.vision_range = 5
        self.speed = 1.0
        self.move_budget = 0.0
        self.stunned = 0

    @property
    def pos(self):
        return (self.x, self.y)

    @property
    def alive(self):
        return self.health > 0

    def move_to(self, x, y):
        self.x, self.y = x, y
        self.steps_taken += 1

    def take_damage(self, amount):
        self.health = max(0, self.health - amount)

    def distance_to(self, other):
        return abs(self.x - other.x) + abs(self.y - other.y)

    def can_see(self, other):
        """Perception: another agent is visible if within vision range."""
        return other.alive and self.distance_to(other) <= self.vision_range

    def prepare_step(self, world):
        """Hook called at the start of each step, before movement budgets are set."""
        pass

    def step_towards(self, env, target_pos, blocked):
        """One step towards a target. Terrain-aware agents use cost-weighted
        paths; otherwise plain BFS. Never moves into an occupied cell."""
        if Agent.terrain_aware and env.terrain:
            path = weighted_path(env, self.pos, target_pos, blocked)
        else:
            path = bfs_path(env, self.pos, target_pos, blocked)
        if path and path[0] not in blocked:
            self.move_to(*path[0])
            return True
        return False

    def update(self, env, world):
        raise NotImplementedError


class JohnConnor(Agent):
    smart_flee = False
    w_threat = 2.0
    w_safe = 1.0
    w_dead_end = 8
    w_guard = 0.5
    sprint_policy = "none"      
    sprint_speed = 2.0
    stamina_max = 10.0
    sprint_cost = 1.0
    stamina_recovery = 0.5
    sprint_close_range = 3
    wounded_hp = 80              

    def __init__(self, x, y):
        super().__init__("John Connor", x, y, health=100, symbol="J")
        self.state = "MOVE_TO_SAFE"
        self.vision_range = 5
        self.stamina = JohnConnor.stamina_max
        self.sprinting = False

    def prepare_step(self, world):
        """Decide whether to sprint this step, trading stamina for speed."""
        self.sprinting = False
        self.speed = 1.0
        policy = JohnConnor.sprint_policy
        if policy == "none":
            return
        seen = self.can_see(world.t1000)
        close = seen and self.distance_to(world.t1000) <= JohnConnor.sprint_close_range
        wounded = self.health <= JohnConnor.wounded_hp
        if policy == "always":
            threatened = seen
        elif policy == "close":
            threatened = close
        else:                                    # "adaptive"
            threatened = close or (seen and wounded)
        if threatened and self.stamina >= JohnConnor.sprint_cost:
            self.sprinting = True
            self.speed = JohnConnor.sprint_speed
            self.stamina -= JohnConnor.sprint_cost
            world.stats["john_sprint_steps"] += 1
            if policy == "adaptive" and wounded and not close:
                world.stats["john_wounded_sprints"] = (
                    world.stats.get("john_wounded_sprints", 0) + 1)
        else:
            self.stamina = min(JohnConnor.stamina_max,
                               self.stamina + JohnConnor.stamina_recovery)

    def update(self, env, world):
        blocked = world.other_positions(self)

        if self.pos == env.safe_zone:
            self.state = "SAFE"
            return

        if self.can_see(world.t1000):
            self.state = "FLEE"
            if JohnConnor.smart_flee:
                self._smart_flee(env, world, blocked)
            else:
                self._flee(env, world.t1000, blocked)
        else:
            self.state = "MOVE_TO_SAFE"
            self.step_towards(env, env.safe_zone, blocked)

    def _flee(self, env, threat, blocked):
        """Original flee: choose the neighbouring cell furthest from the threat."""
        options = [self.pos] + [n for n in env.neighbours(*self.pos) if n not in blocked]

        def score(cell):
            dist_threat = abs(cell[0] - threat.x) + abs(cell[1] - threat.y)
            dist_safe = abs(cell[0] - env.safe_zone[0]) + abs(cell[1] - env.safe_zone[1])
            return (dist_threat, -dist_safe)

        best = max(options, key=score)
        if best != self.pos:
            self.move_to(*best)

    def _smart_flee(self, env, world, blocked):
        """Score each reachable cell: path distance from the threat, path distance
        to safety, dead ends, terrain, and closeness to the T-800."""
        threat, guardian = world.t1000, world.t800
        threat_map = distance_map(env, threat.pos)
        safe_map = distance_map(env, env.safe_zone)
        options = [self.pos] + [n for n in env.neighbours(*self.pos) if n not in blocked]

        def score(cell):
            d_threat = min(threat_map.get(cell, 15), 15)
            d_safe = safe_map.get(cell, 40)
            exits = sum(1 for n in env.neighbours(*cell) if n not in blocked)
            s = JohnConnor.w_threat * d_threat - JohnConnor.w_safe * d_safe
            if exits <= 1:
                s -= JohnConnor.w_dead_end
            if Agent.terrain_aware:
                s -= env.move_cost(*cell) - 1
            if guardian.alive:
                s -= JohnConnor.w_guard * (abs(cell[0] - guardian.x) + abs(cell[1] - guardian.y))
            return s

        best = max(options, key=score)
        if best != self.pos:
            self.move_to(*best)


class T800(Agent):
    def __init__(self, x, y):
        super().__init__("T-800", x, y, health=150, symbol="G")
        self.state = "FOLLOW_JOHN"
        self.vision_range = 7
        self.damage = 15

    def update(self, env, world):
        blocked = world.other_positions(self)
        john, t1000 = world.john, world.t1000

        if self.can_see(t1000) or john.can_see(t1000):
        
            self.state = "INTERCEPT"
            target = self._interception_point(env, john, t1000)
            if target == self.pos:
                self.state = "PROTECT"    
            else:
                self.step_towards(env, target, blocked)
        elif self.distance_to(john) > 2:
            self.state = "FOLLOW_JOHN"
            self.step_towards(env, john.pos, blocked)
        else:
            self.state = "PROTECT"

    def _interception_point(self, env, john, t1000):
        """Pick the walkable cell next to John on the line towards the T-1000,
        so the T-800 stands between John and the threat."""
        dx = (t1000.x > john.x) - (t1000.x < john.x)
        dy = (t1000.y > john.y) - (t1000.y < john.y)
        candidates = [
            (john.x + dx, john.y + dy),
            (john.x + dx, john.y),
            (john.x, john.y + dy),
        ]
        for cell in candidates:
            if cell != john.pos and env.is_walkable(*cell):
                return cell
        return john.pos


class T1000(Agent):
    search_policy = "wander"      
    predict_speed = 1.25          

    def __init__(self, x, y):
        super().__init__("T-1000", x, y, health=200, symbol="T")
        self.speed = 1.25
        self.state = "SEARCH"
        self.vision_range = 8
        self.damage = 20
        self.last_seen_john = None
        self.last_seen_step = None
        self.lost_sight = False

    def update(self, env, world):
        blocked = world.other_positions(self)
        john = world.john

        if self.can_see(john):
            if self.lost_sight:
                world.stats["t1000_reacquisitions"] = (
                    world.stats.get("t1000_reacquisitions", 0) + 1)
                self.lost_sight = False
            self.last_seen_john = john.pos
            self.last_seen_step = world.step_count
            if self.distance_to(john) == 1:
                self.state = "ATTACK"
            elif self.step_towards(env, john.pos, blocked):
                self.state = "PURSUE"
            else:
                self.state = "BREAK_THROUGH"
                self._break_through(env, john, blocked)
        else:
            if self.last_seen_step is not None:
                self.lost_sight = True
            if T1000.search_policy == "predict" and self.last_seen_john is not None:
                self.state = "PREDICT"
                world.stats["t1000_predict_actions"] = (
                    world.stats.get("t1000_predict_actions", 0) + 1)
                self.step_towards(env, self._predicted_position(env, world), blocked)
            else:
                self.state = "SEARCH"
                if self.last_seen_john == self.pos:
                    self.last_seen_john = None
                if self.last_seen_john:
                    self.step_towards(env, self.last_seen_john, blocked)
                else:
                    options = [n for n in env.neighbours(*self.pos) if n not in blocked]
                    if options:
                        self.move_to(*env.rng.choice(options))

    def _predicted_position(self, env, world):
        """Project John along his shortest route to the safe zone, advancing him
        by the time since he was last seen (at an assumed speed)."""
        route = bfs_path(env, self.last_seen_john, env.safe_zone) or []
        if not route:
            return env.safe_zone
        elapsed = world.step_count - self.last_seen_step
        advance = int(elapsed * T1000.predict_speed)
        if advance <= 0:
            target = self.last_seen_john
        else:
            target = route[min(advance, len(route)) - 1]
        if target == self.pos:
            target = env.safe_zone           
        return target

    def _break_through(self, env, john, blocked):
        path = bfs_path(env, self.pos, john.pos)
        if path and path[0] not in blocked:
            self.move_to(*path[0])