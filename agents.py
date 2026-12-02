from pathfinding import bfs_path

class Agent:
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

    def step_towards(self, env, target_pos, blocked):
        """Take one BFS step towards a target cell. Returns True if moved.
        Agents never move into a cell another agent occupies."""
        path = bfs_path(env, self.pos, target_pos, blocked)
        if path and path[0] not in blocked:
            self.move_to(*path[0])
            return True
        return False

    def update(self, env, world):
        raise NotImplementedError

class JohnConnor(Agent):
    def __init__(self, x, y):
        super().__init__("John Connor", x, y, health=100, symbol="J")
        self.state = "MOVE_TO_SAFE"     
        self.vision_range = 5

    def update(self, env, world):
        blocked = world.other_positions(self)

        if self.pos == env.safe_zone:
            self.state = "SAFE"
            return

        if self.can_see(world.t1000):
            self.state = "FLEE"
            self._flee(env, world.t1000, blocked)
        else:
            self.state = "MOVE_TO_SAFE"
            self.step_towards(env, env.safe_zone, blocked)

    def _flee(self, env, threat, blocked):
        """Evade: choose the neighbouring cell furthest from the threat."""
        options = [self.pos] + [n for n in env.neighbours(*self.pos) if n not in blocked]

        def score(cell):
            dist_threat = abs(cell[0] - threat.x) + abs(cell[1] - threat.y)
            dist_safe = abs(cell[0] - env.safe_zone[0]) + abs(cell[1] - env.safe_zone[1])
            return (dist_threat, -dist_safe)   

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

        if self.can_see(world.t1000):
            self.state = "PURSUE_T1000"
            self.step_towards(env, world.t1000.pos, blocked)
        elif self.distance_to(world.john) > 2:
            self.state = "FOLLOW_JOHN"
            self.step_towards(env, world.john.pos, blocked)
        else:
            self.state = "PROTECT"      

class T1000(Agent):
    def __init__(self, x, y):
        super().__init__("T-1000", x, y, health=200, symbol="T")
        self.speed = 1.25
        self.state = "SEARCH"            
        self.vision_range = 8
        self.damage = 20
        self.last_seen_john = None

    def update(self, env, world):
        blocked = world.other_positions(self)
        john = world.john

        if self.can_see(john):
            self.last_seen_john = john.pos
            if self.distance_to(john) == 1:
                self.state = "ATTACK"   
            else:
                self.state = "PURSUE"
                self.step_towards(env, john.pos, blocked)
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