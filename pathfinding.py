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