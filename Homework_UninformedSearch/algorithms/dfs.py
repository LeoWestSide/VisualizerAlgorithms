
ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0, "UP"),
    (1, 0, "DOWN"),
    (0, -1, "LEFT"),
    (0, 1, "RIGHT")
]


def dfs_clean_all(start):

    visited = set()
    actions = []

    reverse_actions = { 
        "UP": "DOWN",
        "DOWN": "UP",
        "LEFT": "RIGHT",
        "RIGHT": "LEFT"
    }

    def dfs(row, col):

        visited.add((row, col))

        actions.append({
            "action": "SUCK",
            "position": [row, col]
        })

        for dr, dc, direction in DIRECTIONS:

            new_row = row + dr
            new_col = col + dc

            next_position = (new_row, new_col)

            if not (
                0 <= new_row < ROWS
                and 0 <= new_col < COLS
            ):
                continue

            if next_position in visited:
                continue

            actions.append({
                "action": direction,
                "position": [new_row, new_col]
            })

            dfs(new_row, new_col)

            actions.append({
                "action": reverse_actions[direction],
                "position": [row, col]
            })

    dfs(start[0], start[1])

    movement_steps = len(actions) - len(visited)

    return {
    "actions": actions,
    "visited_count": len(visited),
    "cleaned_cells": [list(p) for p in visited],
    "movement_steps": movement_steps,
    "total_actions": len(actions)
}
