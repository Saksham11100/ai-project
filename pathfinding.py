from collections import deque


def bfs_path(env, start, goal, blocked=None):
    """Shortest path from start to goal as a list of cells (start excluded).
    Returns [] if already there, or None if no route exists."""
    blocked = blocked or set()
    if start == goal:
        return []
    queue = deque([start])
    came_from = {start: None}
    while queue:
        current = queue.popleft()
        if current == goal:
            break
        for nxt in env.neighbours(*current):
            if nxt not in came_from and (nxt not in blocked or nxt == goal):
                came_from[nxt] = current
                queue.append(nxt)
    if goal not in came_from:
        return None
    path = []
    cell = goal
    while cell != start:
        path.append(cell)
        cell = came_from[cell]
    path.reverse()
    return path

def weighted_path(env, start, goal, blocked=None):
    """Cheapest path (Dijkstra) using env.move_cost, so agents steer around
    hazards and mud when a reasonable detour exists."""
    blocked = blocked or set()
    if start == goal:
        return []
    cost = {start: 0}
    came_from = {start: None}
    frontier = [start]
    done = set()
    while frontier:
        current = min(frontier, key=lambda c: cost[c])
        frontier.remove(current)
        if current == goal:
            break
        done.add(current)
        for nxt in env.neighbours(*current):
            if nxt in blocked and nxt != goal:
                continue
            new_cost = cost[current] + env.move_cost(*nxt)
            if nxt not in cost or new_cost < cost[nxt]:
                cost[nxt] = new_cost
                came_from[nxt] = current
                if nxt not in done and nxt not in frontier:
                    frontier.append(nxt)
    if goal not in came_from:
        return None
    path = []
    cell = goal
    while cell != start:
        path.append(cell)
        cell = came_from[cell]
    path.reverse()
    return path