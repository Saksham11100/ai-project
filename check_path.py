from environment import Environment
from pathfinding import bfs_path

env = Environment(seed=17)
print(bfs_path(env, (18, 4), (19, 0), blocked={(19, 1)}))   
print(bfs_path(env, (18, 4), (19, 0)))                     