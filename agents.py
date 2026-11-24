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
        """Manhattan distance, which suits a 4-direction grid."""
        return abs(self.x - other.x) + abs(self.y - other.y)

    def update(self, env, world):
        """Perceive -> decide -> act. Implemented by each subclass in Step 4."""
        raise NotImplementedError

class JohnConnor(Agent):
    def __init__(self, x, y):
        super().__init__("John Connor", x, y, health=100, symbol="J")
        self.state = "MOVE_TO_SAFE"      
        self.vision_range = 5

    def update(self, env, world):
        pass  # Step 4

class T800(Agent):
    def __init__(self, x, y):
        super().__init__("T-800", x, y, health=150, symbol="G")
        self.state = "FOLLOW_JOHN"       
        self.vision_range = 7
        self.damage = 15

    def update(self, env, world):
        pass  # Step 4

class T1000(Agent):
    def __init__(self, x, y):
        super().__init__("T-1000", x, y, health=200, symbol="T")
        self.state = "SEARCH"            
        self.vision_range = 8
        self.damage = 20
        self.last_seen_john = None

    def update(self, env, world):
        pass  # Step 4