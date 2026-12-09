
import random
import math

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


def simulated_annealing_with_stats(
    start,
    goal,
    initial_temperature=100,
    cooling_rate=0.95,
    min_temperature=0.01
):

    current = start
    path = [start]

    visited = {start}

    temperature = initial_temperature

    while temperature > min_temperature:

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
                and next_position not in path
            ):

                neighbors.append(next_position)

        if not neighbors:
            return None, len(visited)

        next_position = random.choice(neighbors)

        current_h = heuristic(current, goal)
        next_h = heuristic(next_position, goal)

        delta_e = next_h - current_h

        if delta_e < 0:
            accept = True

        else:
            probability = math.exp(
                -delta_e / temperature
            )

            accept = random.random() < probability

        if accept:

            current = next_position

            path.append(current)
            visited.add(current)

        temperature *= cooling_rate

    if current == goal:
        return path, len(visited)

    return None, len(visited)


def simulated_annealing(start, goal):
    path, _ = simulated_annealing_with_stats(start, goal)
    return path
