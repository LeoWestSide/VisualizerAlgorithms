
ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1)
]


def heuristic(position, goal):
    return (
        abs(position[0] - goal[0])
        + abs(position[1] - goal[1])
    )


def hill_climbing_with_stats(start, goal):

    current = start
    path = [start]

    visited = {start}

    while True:

        if current == goal:
            return path, len(visited)

        row, col = current

        neighbors = []

        for dr, dc in DIRECTIONS:

            new_row = row + dr
            new_col = col + dc

            next_position = (new_row, new_col)

            if (
                0 <= new_row < ROWS
                and 0 <= new_col < COLS
                and next_position not in visited
            ):

                h = heuristic(next_position, goal)

                neighbors.append((h, next_position))

        if not neighbors:
            return None, len(visited)

        neighbors.sort(key=lambda x: x[0])

        best_h, best_node = neighbors[0]

        current_h = heuristic(current, goal)

        if best_h >= current_h:
            return None, len(visited)

        current = best_node

        path.append(current)
        visited.add(current)


def hill_climbing(start, goal):
    path, _ = hill_climbing_with_stats(start, goal)
    return path
