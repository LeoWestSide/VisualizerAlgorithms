ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0, "UP"),
    (1, 0, "DOWN"),
    (0, -1, "LEFT"),
    (0, 1, "RIGHT")
]


def dls_clean_all(start, depth_limit):

    visited = set()
    best_depth = {}
    actions = []

    movement_steps = 0
    cutoff = False

    reverse_actions = {
        "UP": "DOWN",
        "DOWN": "UP",
        "LEFT": "RIGHT",
        "RIGHT": "LEFT"
    }

    def dfs(row, col, depth):

        nonlocal cutoff, movement_steps

        position = (row, col)

        if position not in visited:
            visited.add(position)

            actions.append({
                "action": "SUCK",
                "position": [row, col]
            })

        best_depth[position] = depth

        if len(visited) == ROWS * COLS:
            return True

        if depth >= depth_limit:

            for dr, dc, direction in DIRECTIONS:

                new_row = row + dr
                new_col = col + dc

                if not (
                    0 <= new_row < ROWS
                    and 0 <= new_col < COLS
                ):
                    continue

                next_position = (new_row, new_col)
                next_depth = depth + 1

                if (
                    next_position not in best_depth
                    or next_depth < best_depth[next_position]
                ):
                    cutoff = True
                    break

            return False

        for dr, dc, direction in DIRECTIONS:

            new_row = row + dr
            new_col = col + dc

            if not (
                0 <= new_row < ROWS
                and 0 <= new_col < COLS
            ):
                continue

            next_position = (new_row, new_col)
            next_depth = depth + 1

            if (
                next_position in best_depth
                and next_depth >= best_depth[next_position]
            ):
                continue

            actions.append({
                "action": direction,
                "position": [new_row, new_col]
            })

            movement_steps += 1

            if dfs(new_row, new_col, next_depth):
                return True

            actions.append({
                "action": reverse_actions[direction],
                "position": [row, col]
            })

            movement_steps += 1

        return False

    success = dfs(start[0], start[1], 0)

    return {
        "actions": actions,
        "visited_count": len(visited),
        "cleaned_cells": [list(p) for p in visited],
        "movement_steps": movement_steps,
        "total_actions": len(actions),
        "depth_limit": depth_limit,
        "cutoff": cutoff and not success,
        "success": success
    }


def ids_clean_all(start):

    depth_limit = 0
    iterations = []

    while True:

        result = dls_clean_all(start, depth_limit)

        iterations.append({
            "depth_limit": depth_limit,
            "visited_count": result["visited_count"],
            "cutoff": result["cutoff"],
            "success": result["success"]
        })

        if result["success"] or not result["cutoff"]:
            result["iterations"] = iterations
            result["total_iterations"] = len(iterations)

            return result

        depth_limit += 1