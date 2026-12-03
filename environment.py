import random

EMPTY, WALL, SAFE = 0, 1, 2
HAZARD, MUD = "hazard", "mud"
HAZARD_DAMAGE = 5

class Environment:
    def __init__(self, width=20, height=20, obstacle_ratio=0.15, seed=None, terrain=False):
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.grid = [[EMPTY] * width for _ in range(height)]
        self._place_obstacles(obstacle_ratio)
        self.safe_zone = (width - 2, height - 2)
        self.grid[self.safe_zone[1]][self.safe_zone[0]] = SAFE
        self.terrain = {}                      
        if terrain:
            self._place_terrain(seed)

    def _place_obstacles(self, ratio):
        for y in range(self.height):
            for x in range(self.width):
                if self.rng.random() < ratio:
                    self.grid[y][x] = WALL

    def in_bounds(self, x, y):
        return 0 <= x < self.width and 0 <= y < self.height

    def is_walkable(self, x, y):
        return self.in_bounds(x, y) and self.grid[y][x] != WALL

    def neighbours(self, x, y):
        """Walkable 4-directional neighbours."""
        for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
            nx, ny = x + dx, y + dy
            if self.is_walkable(nx, ny):
                yield nx, ny

    def random_free_cell(self):
        while True:
            x = self.rng.randrange(self.width)
            y = self.rng.randrange(self.height)
            if self.grid[y][x] == EMPTY:
                return x, y