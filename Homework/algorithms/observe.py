"""Robot hút bụi trong môi trường quan sát toàn phần / một phần."""
from collections import deque


def neighbors(p):
    for r, c in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if 0 <= p[0] + r < 6 and 0 <= p[1] + c < 6:
            yield p[0] + r, p[1] + c


def path_to_nearest(start, targets):
    queue, seen = deque([[start]]), {start}
    while queue:
        path = queue.popleft()
        if path[-1] in targets:
            return path
        for n in neighbors(path[-1]):
            if n not in seen:
                seen.add(n)
                queue.append(path + [n])


def around(p):
    """Cảm biến: vùng 3x3 quanh robot."""
    return {(r, c) for r in range(6) for c in range(6)
            if abs(r - p[0]) <= 1 and abs(c - p[1]) <= 1}


def clean(start, dirt, partial):
    """Sinh danh sách sự kiện. partial=True: chỉ biết những ô đã nhìn thấy."""
    everything = {(r, c) for r in range(6) for c in range(6)}
    pos, left, events = start, set(dirt), []
    seen = around(pos) if partial else everything
    while True:
        if partial:
            seen = seen | around(pos)
            events.append(("see", frozenset(seen)))
        if pos in left:
            left.remove(pos)
            events.append(("suck", pos))
        # Ưu tiên bụi đã biết; hết thì đi khám phá ô chưa thấy
        targets = (left & seen) or (everything - seen)
        if not targets:
            return events
        pos = path_to_nearest(pos, targets)[1]
        events.append(("move", pos))
