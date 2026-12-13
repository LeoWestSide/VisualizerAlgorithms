import heapq

ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1)
]

def gbfs():
    pass


def heuristic(position, goal):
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


def gbfs_with_stats(start, goal):

    frontier = []
    heapq.heappush(
        frontier,
        (heuristic(start, goal), 0, [start])
    )

    visited = {start}
    counter = 1

    while frontier:

        _, _, path = heapq.heappop(frontier)
        current = path[-1]

        if current == goal:
            return path, len(visited)

        for neighbor in get_neighbors(current):

            if neighbor not in visited:

                visited.add(neighbor)

                new_path = path + [neighbor]

                heapq.heappush(
                    frontier,
                    (
                        heuristic(neighbor, goal),
                        counter,
                        new_path
                    )
                )

                counter += 1

    return None, len(visited)


def gbfs(start, goal):
    path, _ = gbfs_with_stats(start, goal)
    return path