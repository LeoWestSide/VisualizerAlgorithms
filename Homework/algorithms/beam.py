ROWS = COLS = 6
DIRECTIONS = [(-1,0,"UP"), (1,0,"DOWN"), (0,-1,"LEFT"), (0,1,"RIGHT")]


def heuristic(position, goal):
    return (
        abs(position[0] - goal[0])
        + abs(position[1] - goal[1])
    )


def local_beam_search(start, goal, beam_width=3):

    start = tuple(start)
    goal = tuple(goal)

    if beam_width < 1:
        raise ValueError("Beam Width phải lớn hơn 0.")

    if start == goal:
        return [start], 1, [start], []

    beam = [[start]]

    visited = {start}
    expanded_order = []
    beam_history = []

    while beam:

        candidates = []

        for current_path in beam:

            current = current_path[-1]

            expanded_order.append(current)

            if current == goal:
                return (
                    current_path,
                    len(visited),
                    expanded_order,
                    beam_history
                )

            for dr, dc, direction in DIRECTIONS:

                nr = current[0] + dr
                nc = current[1] + dc

                if not (
                    0 <= nr < ROWS
                    and 0 <= nc < COLS
                ):
                    continue

                neighbor = (nr, nc)

                if neighbor in current_path:
                    continue

                new_path = current_path + [neighbor]

                candidates.append(new_path)

                visited.add(neighbor)

        if not candidates:
            break

        unique_candidates = {}

        for path in candidates:

            position = path[-1]

            if (
                position not in unique_candidates
                or len(path) < len(unique_candidates[position])
            ):
                unique_candidates[position] = path

        candidates = list(unique_candidates.values())

        candidates.sort(
            key=lambda path: (
                heuristic(path[-1], goal),
                len(path)
            )
        )

        beam = candidates[:beam_width]

        beam_history.append([
            path[-1] for path in beam
        ])

        for path in beam:

            if path[-1] == goal:

                return (
                    path,
                    len(visited),
                    expanded_order,
                    beam_history
                )

    return None, len(visited), expanded_order, beam_history
