
from collections import deque

ROWS = 6
COLS = 6

DIRECTIONS = [
    (-1, 0),  
    (1, 0),   
    (0, -1),  
    (0, 1)    
]


def bfs_with_stats(start, goal):

    queue = deque([[start]])

    visited = set()
    visited.add(start)

    while queue:

        path = queue.popleft()

        current = path[-1]

        if current == goal:
            return path, len(visited)

        row, col = current

        for dr, dc in DIRECTIONS:

            new_row = row + dr
            new_col = col + dc

            next_position = (new_row, new_col)

            if (
                0 <= new_row < ROWS
                and 0 <= new_col < COLS
                and next_position not in visited
            ):

                visited.add(next_position)

                new_path = path + [next_position]

                queue.append(new_path)

    return None, len(visited)

def bfs(start, goal):
    """Giữ API cũ: chỉ trả về đường đi."""
    path, _ = bfs_with_stats(start, goal)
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
