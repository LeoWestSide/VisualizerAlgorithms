"""CSP: chọn dung dịch lau cho từng phòng, hai phòng kề nhau phải khác nhau."""
LAYOUT = ["AABBCC", "AABBCC", "ADDEEC", "FDDEEG", "FFHHGG", "FFHHGG"]
ROOMS = "ABCDEFGH"
NEIGHBORS = {x: set() for x in ROOMS}
for r in range(6):
    for c in range(6):
        for rr, cc in ((r + 1, c), (r, c + 1)):
            if rr < 6 and cc < 6 and LAYOUT[r][c] != LAYOUT[rr][cc]:
                NEIGHBORS[LAYOUT[r][c]].add(LAYOUT[rr][cc])
                NEIGHBORS[LAYOUT[rr][cc]].add(LAYOUT[r][c])


def solve(colors, forward_checking):
    """Trả về (tìm được?, sự kiện, số lần gán)."""
    events, assigned, count = [], {}, 0

    def backtrack(domains):
        nonlocal count
        if len(assigned) == len(ROOMS):
            return True
        room = next(x for x in ROOMS if x not in assigned)
        for color in domains[room]:
            if any(assigned.get(n) == color for n in NEIGHBORS[room]):
                continue
            assigned[room] = color
            count += 1
            events.append(("paint", room, color))
            new = dict(domains)
            ok = True
            if forward_checking:   # loại màu vừa chọn khỏi các phòng kề chưa gán
                for n in NEIGHBORS[room] - assigned.keys():
                    new[n] = [v for v in new[n] if v != color]
                    if not new[n]:
                        events.append(("note", f"Phòng {n} hết lựa chọn, cắt nhánh"))
                        ok = False
                        break
            if ok and backtrack(new):
                return True
            del assigned[room]
            events.append(("paint", room, None))
        return False

    found = backtrack({x: list(range(colors)) for x in ROOMS})
    return found, events, count
