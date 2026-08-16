import heapq

def heuristic(a, b):
    """Manhattan distance — correct for 4-directional grid movement."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar(grid_width, grid_height, obstacles, start, goal, rng):
    """
    Returns a list of (x, y) tuples from start → goal (exclusive of start),
    or an empty list if no path exists.

    obstacles: set of (x, y) cells that cannot be entered.
    """
    if start == goal:
        return []

    open_heap = []
    heapq.heappush(open_heap, (0, start))

    came_from = {}
    g_score = {start: 0}
    f_score = {start: heuristic(start, goal)}

    while open_heap:
        _, current = heapq.heappop(open_heap)

        if current == goal:
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.reverse()
            return path

        x, y = current
        
        neighbours = [(0, 1), (0, -1), (1, 0), (-1, 0)]        
        rng.shuffle(neighbours)
        
        for dx, dy in neighbours:
            neighbour = (x + dx, y + dy)
            nx, ny = neighbour

            if not (0 <= nx < grid_width and 0 <= ny < grid_height):
                continue
            if neighbour in obstacles:
                continue

            tentative_g = g_score[current] + 1

            if tentative_g < g_score.get(neighbour, float("inf")):
                came_from[neighbour] = current
                g_score[neighbour] = tentative_g
                f_score[neighbour] = tentative_g + heuristic(neighbour, goal)
                heapq.heappush(open_heap, (f_score[neighbour], neighbour))

    return []  # No path found