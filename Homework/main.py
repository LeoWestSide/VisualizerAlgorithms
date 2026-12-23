import random
import tkinter as tk
from tkinter import ttk

from algorithms.bfs import bfs_with_stats
from algorithms.dfs import dfs_clean_all
from algorithms.dls import dls_clean_all
from algorithms.ids import ids_clean_all
from algorithms.ucs import ucs_with_stats
from algorithms.gbfs import gbfs_with_stats
from algorithms.astar import astar_with_stats
from algorithms.rbfs import rbfs_with_stats
from algorithms.hill_climbing import hill_climbing_with_stats
from algorithms.sa import simulated_annealing_with_stats
from algorithms.beam import local_beam_search
from algorithms.and_or import and_or_search
from algorithms.observe import clean, around
from algorithms import csp

CELL, SIZE = 90, 6
PATH_SEARCH = {"BFS": bfs_with_stats, "UCS": ucs_with_stats, "GBFS": gbfs_with_stats,
               "A*": astar_with_stats, "RBFS": rbfs_with_stats,
               "Hill Climbing": hill_climbing_with_stats}
GROUPS = {
    "Tìm kiếm mù": ["BFS", "DFS", "DLS", "IDS", "UCS"],
    "Có thông tin": ["GBFS", "A*", "RBFS"],
    "Cục bộ": ["Hill Climbing", "Simulated Annealing", "Local Beam Search"],
    "Môi trường phức tạp": ["And-Or Search", "Fully Observed", "Partially Observed"],
    "CSP": ["Backtracking", "Forward Checking"],
}
CLEAN_ALL = ["DFS", "DLS", "IDS"]
OBSERVE = ["Fully Observed", "Partially Observed"]
CSP = GROUPS["CSP"]
PAINT = ["#f4a6a6", "#9fd3a8", "#9cc3f0", "#f5d67b"]
NAMES = {(-1, 0): "lên", (1, 0): "xuống", (0, -1): "trái", (0, 1): "phải"}
CELLS = [(r, c) for r in range(SIZE) for c in range(SIZE)]


def center(p):
    return p[1] * CELL + CELL / 2, p[0] * CELL + CELL / 2


class App:
    def __init__(self, root):
        self.root = root
        root.title("Robot hút bụi - Mô phỏng thuật toán")
        root.configure(bg="#eef2f5")
        ttk.Style().theme_use("clam")
        self.start, self.goal = (0, 0), (5, 5)
        self.dirt0 = set(random.sample(CELLS, 9))
        self.build()
        self.reset()

    def build(self):
        side = ttk.Frame(self.root, padding=10)
        side.pack(side="left", fill="y")
        self.tree = ttk.Treeview(side, show="tree", height=21, selectmode="browse")
        for group, names in GROUPS.items():
            g = self.tree.insert("", "end", text=group, open=True)
            for n in names:
                self.tree.insert(g, "end", iid=n, text=n)
        self.tree.pack(fill="x")
        self.tree.selection_set("BFS")
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.reset())

        self.click = tk.StringVar(value="start")
        for value, text in (("start", "Đặt trạm xuất phát"), ("goal", "Đặt đích"),
                            ("dirt", "Thêm / xoá bụi")):
            ttk.Radiobutton(side, text=text, value=value, variable=self.click).pack(anchor="w")

        self.params = {}
        for key, text, value in (("depth", "Độ sâu (DLS)", 35), ("k", "Beam width", 3),
                                 ("temp", "Nhiệt độ (SA)", 100), ("cool", "Hệ số nguội", 0.95),
                                 ("colors", "Số dung dịch (CSP, 3-4)", 4)):
            row = ttk.Frame(side)
            row.pack(fill="x")
            ttk.Label(row, text=text).pack(side="left")
            self.params[key] = tk.StringVar(value=str(value))
            ttk.Entry(row, textvariable=self.params[key], width=6).pack(side="right")

        main = ttk.Frame(self.root, padding=10)
        main.pack(side="left")
        bar = ttk.Frame(main)
        bar.pack(fill="x")
        for text, command in (("▶ Chạy", self.run), ("Tạm dừng / Tiếp", self.toggle),
                              ("Từng bước", self.step), ("Làm lại", self.reset)):
            ttk.Button(bar, text=text, command=command).pack(side="left", padx=2)
        self.speed = tk.IntVar(value=12)
        ttk.Scale(bar, from_=30, to=3, variable=self.speed).pack(side="right")
        ttk.Label(bar, text="Tốc độ").pack(side="right", padx=4)
        self.canvas = tk.Canvas(main, width=CELL * SIZE, height=CELL * SIZE, highlightthickness=0)
        self.canvas.pack(pady=8)
        self.canvas.bind("<Button-1>", self.on_click)
        self.status = ttk.Label(main, font=("Segoe UI", 11, "bold"))
        self.status.pack(anchor="w")
        self.log = tk.Listbox(main, height=5, relief="flat")
        self.log.pack(fill="x")

    @property
    def name(self):
        picked = self.tree.selection()
        return picked[0] if picked and self.tree.parent(picked[0]) else "BFS"

    def reset(self):
        if getattr(self, "job", None):
            self.root.after_cancel(self.job)
        self.job, self.playing, self.anim = None, False, []
        self.events, self.index = [], 0
        self.pos, self.angle = self.start, (0, 1)
        self.xy = center(self.start)
        self.trail, self.looked, self.paint = [self.xy], set(), {}
        self.dirt = set(CELLS) if self.name in CLEAN_ALL else set(self.dirt0)
        if self.name in PATH_SEARCH or self.name in ("Simulated Annealing",
                                                     "Local Beam Search", "And-Or Search"):
            self.dirt = set()
        self.seen = around(self.start) if self.name == "Partially Observed" else set(CELLS)
        self.log.delete(0, "end")
        self.status.config(text=f"{self.name}: bấm Chạy để bắt đầu")
        self.draw()

    def on_click(self, e):
        p = (e.y // CELL, e.x // CELL)
        if p not in CELLS:
            return
        if self.click.get() == "start":
            self.start = p
        elif self.click.get() == "goal":
            self.goal = p
        else:
            self.dirt0 ^= {p}
        self.reset()

    # ---------- Tạo danh sách sự kiện từ thuật toán ----------
    def plan(self):
        name, s, g = self.name, self.start, self.goal
        num = lambda key: float(self.params[key].get())
        if name in CSP:
            colors = int(num("colors"))
            if colors not in (3, 4):
                raise ValueError("Số dung dịch phải là 3 hoặc 4")
            found, events, count = csp.solve(colors, name == "Forward Checking")
            result = "Tìm được lời giải" if found else "Vô nghiệm"
            return events, f"{result}, {count} lần gán"
        if name in OBSERVE:
            events = clean(s, self.dirt, name == "Partially Observed")
            return events, f"Sạch toàn bộ, {sum(e[0] == 'move' for e in events)} bước"
        if name in CLEAN_ALL:
            if name == "DLS":
                r = dls_clean_all(s, int(num("depth")))
            else:
                r = (dfs_clean_all if name == "DFS" else ids_clean_all)(s)
            events = [("suck" if a["action"] == "SUCK" else "move", tuple(a["position"]))
                      for a in r["actions"]]
            return events, f"Đã tới {r['visited_count']}/36 ô, {r['movement_steps']} bước"
        if name == "And-Or Search":
            plan = and_or_search(s, g)
            events, p = [], s
            while p != g:
                if random.random() < 0.3:
                    events.append(("note", "Sàn trơn! Đứng yên, làm lại hành động"))
                else:
                    p = plan[p]
                    events.append(("move", p))
            return events, f"Kế hoạch cho {len(plan)} trạng thái, đã tới đích"
        looks = []
        if name == "Local Beam Search":
            path, visited, expanded, _ = local_beam_search(s, g, int(num("k")))
            looks = [("look", p) for p in expanded]
        elif name == "Simulated Annealing":
            temp, cool = num("temp"), num("cool")
            if temp <= 0 or not 0 < cool < 1:
                raise ValueError("Cần nhiệt độ > 0 và 0 < hệ số nguội < 1")
            path, visited = simulated_annealing_with_stats(s, g, temp, cool)
        else:
            path, visited = PATH_SEARCH[name](s, g)
        if path is None:
            return looks, f"Không tìm được đường (đã xét {visited} ô)"
        return (looks + [("move", tuple(p)) for p in path[1:]],
                f"Đường đi {len(path) - 1} bước, đã xét {visited} ô")

    # ---------- Phát mô phỏng ----------
    def load(self):
        self.reset()
        try:
            self.events, self.summary = self.plan()
        except ValueError as error:
            self.status.config(text=f"Kiểm tra tham số: {error}")
            return False
        return True

    def run(self):
        if self.load():
            self.playing = True
            self.tick()

    def toggle(self):
        self.playing = bool(self.events) and not self.playing
        if self.playing and not self.job:
            self.tick()

    def step(self):
        if not self.events and not self.load():
            return
        self.playing = False
        if not self.job:
            self.tick()

    def tick(self):
        self.job = None
        if self.anim:                       # đang trượt giữa hai ô
            self.xy = self.anim.pop(0)
        elif self.index < len(self.events):
            self.apply(self.events[self.index])
            self.index += 1
        self.draw()
        done = self.index >= len(self.events) and not self.anim
        if done:
            self.status.config(text=f"{self.name}: {self.summary}")
            self.playing = False
        elif self.playing or self.anim:
            self.job = self.root.after(self.speed.get() * (1 if self.anim else 4), self.tick)

    def apply(self, event):
        kind, value = event[0], event[1]
        text = value
        if kind == "move":
            self.angle = (value[0] - self.pos[0], value[1] - self.pos[1])
            (x1, y1), (x2, y2) = self.xy, center(value)
            self.anim = [(x1 + (x2 - x1) * i / 8, y1 + (y2 - y1) * i / 8) for i in range(1, 9)]
            self.trail.append((x2, y2))
            self.pos = value
            text = f"Đi {NAMES.get(self.angle, '')} tới {value}"
        elif kind == "suck":
            self.dirt.discard(value)
            text = f"Hút bụi tại {value}"
        elif kind == "look":
            self.looked.add(value)
            text = f"Xét ô {value}"
        elif kind == "see":
            self.seen = value
            text = f"Cảm biến: đã biết {len(value)}/36 ô"
        elif kind == "paint":
            room, color = value, event[2]
            if color is None:
                del self.paint[room]
                text = f"Quay lui: bỏ gán phòng {room}"
            else:
                self.paint[room] = color
                text = f"Gán phòng {room} = dung dịch {color + 1}"
                r = next(r for r in range(6) if room in csp.LAYOUT[r])
                self.xy = center((r, csp.LAYOUT[r].index(room)))
        self.status.config(text=text)
        self.log.insert(0, f"{self.index + 1}. {text}")

    # ---------- Vẽ ----------
    def draw(self):
        c = self.canvas
        c.delete("all")
        is_csp = self.name in CSP
        for r, col in CELLS:
            x, y = col * CELL, r * CELL
            room = csp.LAYOUT[r][col]
            fill = "#e9d3ad" if (r + col) % 2 else "#efdcbc"        # sàn gỗ
            if is_csp:
                fill = PAINT[self.paint[room]] if room in self.paint else "#e8e8e8"
            elif (r, col) in self.looked:
                fill = "#d9c6ee"
            c.create_rectangle(x, y, x + CELL, y + CELL, fill=fill, outline="#cbb08a")
            if is_csp:
                c.create_text(x + 14, y + 14, text=room, font=("Segoe UI", 11, "bold"))
                # tường ngăn giữa các phòng
                if col < 5 and csp.LAYOUT[r][col + 1] != room:
                    c.create_line(x + CELL, y, x + CELL, y + CELL, width=6, fill="#4b5563")
                if r < 5 and csp.LAYOUT[r + 1][col] != room:
                    c.create_line(x, y + CELL, x + CELL, y + CELL, width=6, fill="#4b5563")
        if not is_csp:
            x, y = center(self.start)                               # trạm sạc
            c.create_rectangle(x - 36, y - 36, x + 36, y + 36, outline="#15803d", width=4)
            if self.name not in CLEAN_ALL + OBSERVE:                # cờ đích
                x, y = center(self.goal)
                c.create_line(x - 12, y + 28, x - 12, y - 28, width=4)
                c.create_polygon(x - 10, y - 28, x + 24, y - 17, x - 10, y - 5, fill="#dc2626")
            for p in self.dirt:
                x, y = center(p)
                for dx, dy, s in ((-14, -6, 6), (6, -12, 4), (10, 9, 7), (-5, 14, 3)):
                    c.create_oval(x + dx - s, y + dy - s, x + dx + s, y + dy + s,
                                  fill="#7c6651", outline="")
            for r, col in set(CELLS) - set(self.seen):              # vùng chưa thấy
                x, y = col * CELL, r * CELL
                c.create_rectangle(x, y, x + CELL, y + CELL, fill="#475569", outline="#64748b")
                c.create_text(x + CELL / 2, y + CELL / 2, text="?", fill="white", font=("Segoe UI", 18))
            if len(self.trail) > 1:
                c.create_line(*self.trail[:-1], self.xy, fill="#0d9488", width=3, dash=(6, 4))
        self.draw_robot(*self.xy)

    def draw_robot(self, x, y):
        c = self.canvas
        dy, dx = self.angle if self.angle in NAMES else (0, 1)

        def circle(forward, side, r, fill, outline=""):
            px, py = x + dx * forward - dy * side, y + dy * forward + dx * side
            c.create_oval(px - r, py - r, px + r, py + r, fill=fill, outline=outline, width=2)

        circle(0, 0, 31, "#b8a487")                    # bóng đổ
        for side in (-27, 27):
            circle(-4, side, 9, "#111827")             # bánh xe
        for side in (-18, 18):
            circle(23, side, 8, "#f59e0b")             # chổi quét
        circle(0, 0, 28, "#f8fafc", "#334155")         # thân
        circle(-4, 0, 12, "#334155")                   # nắp cảm biến
        circle(-4, 0, 5, "#22d3ee")
        for side in (-8, 8):
            circle(17, side, 4, "#0f172a")             # mắt


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
