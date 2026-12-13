ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0, "UP"),
    (1, 0, "DOWN"),
    (0, -1, "LEFT"),
    (0, 1, "RIGHT")
]


def local_beam_clean_all(start, beam_width=3):

    visited = set()
    best_depth = {}
    actions = []

    movement_steps = 0
    iterations = []

    reverse_actions = {
        "UP": "DOWN",
        "DOWN": "UP",
        "LEFT": "RIGHT",
        "RIGHT": "LEFT"
    }

    start_position = tuple(start)

    visited.add(start_position)

    actions.append({
        "action": "SUCK",
        "position": list(start_position)
    })

    best_depth[start_position] = 0

    beam = [start_position]
    depth = 0

    while beam:

        if len(visited) == ROWS * COLS:
            break

        candidates = []

        for row, col in beam:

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

                candidates.append({
                    "position": next_position,
                    "parent": (row, col),
                    "action": direction,
                    "depth": next_depth
                })

        if not candidates:
            break

        unique_candidates = {}

        for candidate in candidates:

            position = candidate["position"]

            if (
                position not in unique_candidates
                or candidate["depth"]
                < unique_candidates[position]["depth"]
            ):
                unique_candidates[position] = candidate

        candidates = list(unique_candidates.values())

        candidates.sort(
            key=lambda x: (
                x["position"] in visited,
                x["depth"]
            )
        )

        selected = candidates[:beam_width]

        next_beam = []

        for candidate in selected:

            position = candidate["position"]
            direction = candidate["action"]

            actions.append({
                "action": direction,
                "position": list(position)
            })

            movement_steps += 1

            if position not in visited:

                visited.add(position)

                actions.append({
                    "action": "SUCK",
                    "position": list(position)
                })

            best_depth[position] = candidate["depth"]

            next_beam.append(position)

        iterations.append({
            "depth": depth + 1,
            "beam": [list(p) for p in next_beam],
            "visited_count": len(visited),
            "candidates_count": len(candidates)
        })

        beam = next_beam
        depth += 1

    success = len(visited) == ROWS * COLS

    return {
        "actions": actions,
        "visited_count": len(visited),
        "cleaned_cells": [list(p) for p in visited],
        "movement_steps": movement_steps,
        "total_actions": len(actions),
        "beam_width": beam_width,
        "total_iterations": len(iterations),
        "iterations": iterations,
        "success": success
    } 