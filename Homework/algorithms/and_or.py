"""And-Or Search trên sàn trơn: mỗi lệnh di chuyển có thể thành công HOẶC bị trượt (đứng yên)."""
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def and_or_search(start, goal):
    """Trả về kế hoạch {ô: ô cần đi tới}; None nếu không tìm được."""
    plan = {}

    def or_search(state, path):          # OR: robot được CHỌN hành động
        if state == goal or state in plan:
            return True
        nexts = [(state[0] + r, state[1] + c) for r, c in MOVES]
        nexts.sort(key=lambda p: abs(p[0] - goal[0]) + abs(p[1] - goal[1]))
        for target in nexts:
            inside = 0 <= target[0] < 6 and 0 <= target[1] < 6
            if inside and target not in path and and_search([target, state], state, path):
                plan[state] = target
                return True
        return False

    def and_search(outcomes, state, path):   # AND: phải xử lý MỌI kết quả
        # outcome == state nghĩa là bị trượt: lặp lại hành động (kế hoạch có vòng lặp)
        return all(o == state or or_search(o, path | {state}) for o in outcomes)

    return plan if or_search(start, frozenset()) else None
