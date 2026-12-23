import heapq

ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0, "UP"),
    (1, 0, "DOWN"),
    (0, -1, "LEFT"),
    (0, 1, "RIGHT")
]


def ucs(start, goal):
    start = tuple(start)
    goal = tuple(goal)

    if start == goal:
        return [start], 0, 1

    priority_queue = []
    heapq.heappush(priority_queue, (0, [start]))

    visited = {}

    while priority_queue:
        cost, path = heapq.heappop(priority_queue)
        current = path[-1]

        if current in visited and visited[current] <= cost:
            continue

        visited[current] = cost

        if current == goal:
            return path, cost, len(visited)

        row, col = current

        for dr, dc, direction in DIRECTIONS:
            new_row = row + dr
            new_col = col + dc

            if not (0 <= new_row < ROWS and 0 <= new_col < COLS):
                continue

            next_position = (new_row, new_col)
            new_cost = cost + 1

            if next_position not in visited or new_cost < visited[next_position]:
                new_path = path + [next_position]
                heapq.heappush(priority_queue, (new_cost, new_path))

    return None, float("inf"), len(visited)


def ucs_with_stats(start, goal):
    path, _, visited_count = ucs(start, goal)
    return path, visited_count


def get_actions(path):
    if not path:
        return []

    actions = []

    for i in range(1, len(path)):
        previous = path[i - 1]
        current = path[i]

        dr = current[0] - previous[0]
        dc = current[1] - previous[1]

        if dr == -1:
            direction = "UP"
        elif dr == 1:
            direction = "DOWN"
        elif dc == -1:
            direction = "LEFT"
        else:
            direction = "RIGHT"

        actions.append({
            "action": direction,
            "position": list(current)
        })

    return actions