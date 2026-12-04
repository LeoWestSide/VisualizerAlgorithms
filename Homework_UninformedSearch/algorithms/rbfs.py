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


def rbfs_with_stats(start, goal):

    visited = set()

    def recursive_search(current, g, f_limit, path, f_current):

        visited.add(current)

        # Goal test
        if current == goal:
            return path, f_current

        successors = []

        row, col = current

        # Generate successors
        for dr, dc in DIRECTIONS:

            new_row = row + dr
            new_col = col + dc

            next_position = (new_row, new_col)

            if (
                0 <= new_row < ROWS
                and 0 <= new_col < COLS
                and next_position not in path
            ):

                new_g = g + 1

                new_f = max(
                    new_g + heuristic(next_position, goal),
                    f_current
                )

                successors.append([
                    new_f,
                    next_position,
                    new_g
                ])

        if not successors:
            return None, float("inf")

        while True:

            # Sort successors by f(n)
            successors.sort(key=lambda x: x[0])

            best_f, best_node, best_g = successors[0]

            # Check f-limit
            if best_f > f_limit:
                return None, best_f

            # Find alternative path
            if len(successors) > 1:
                alternative = successors[1][0]
            else:
                alternative = float("inf")

            # Recursive call
            result, new_f = recursive_search(
                best_node,
                best_g,
                min(f_limit, alternative),
                path + [best_node],
                best_f
            )

            # Update backed-up f-value
            successors[0][0] = new_f

            if result is not None:
                return result, new_f

    path, _ = recursive_search(
        start,
        0,
        float("inf"),
        [start],
        heuristic(start, goal)
    )

    return path, len(visited)


def rbfs(start, goal):
    """Giữ API cũ: chỉ trả về đường đi."""
    path, _ = rbfs_with_stats(start, goal)
    return path


def get_actions(path):

    if not path:
        return []

    actions = []

    actions.append({
        "action": "SUCK",
        "position": list(path[0])
    })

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

        actions.append({
            "action": "SUCK",
            "position": list(current)
        })

    return actions