import heapq

ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1)
]


def heuristic(position, goal):
    """Manhattan Distance."""
    return (
        abs(position[0] - goal[0])
        + abs(position[1] - goal[1])
    )


def get_neighbors(position):
    row, col = position
    neighbors = []

    for dr, dc in DIRECTIONS:

        new_row = row + dr
        new_col = col + dc

        if 0 <= new_row < ROWS and 0 <= new_col < COLS:
            neighbors.append((new_row, new_col))

    return neighbors


def astar_with_stats(start, goal):

    frontier = []

    heapq.heappush(
        frontier,
        (heuristic(start, goal), 0, 0, [start])
    )

    visited = set()
    best_cost = {start: 0}
    counter = 1

    while frontier:

        f, g, _, path = heapq.heappop(frontier)

        current = path[-1]

        if current in visited:
            continue

        visited.add(current)

        if current == goal:
            return path, len(visited)

        for neighbor in get_neighbors(current):

            new_g = g + 1

            if new_g < best_cost.get(neighbor, float("inf")):

                best_cost[neighbor] = new_g

                new_path = path + [neighbor]

                new_f = new_g + heuristic(neighbor, goal)

                heapq.heappush(
                    frontier,
                    (new_f, new_g, counter, new_path)
                )

                counter += 1

    return None, len(visited)


def astar(start, goal):
    """Giữ API cũ: chỉ trả về đường đi."""
    path, _ = astar_with_stats(start, goal)
    return path