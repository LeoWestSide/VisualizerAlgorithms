
import tkinter as tk
from tkinter import ttk, messagebox

from algorithms.bfs import bfs_with_stats, get_actions
from algorithms.dfs import dfs_clean_all
from algorithms.ucs import ucs, get_actions as ucs_get_actions
from algorithms.dls import dls_clean_all
from algorithms.ids import ids_clean_all
from algorithms.gbfs import gbfs_with_stats
from algorithms.astar import astar_with_stats
from algorithms.rbfs import rbfs_with_stats
from algorithms.hill_climbing import hill_climbing_with_stats
from algorithms.sa import simulated_annealing_with_stats


ROWS = 6
COLS = 6
CELL = 76
PAD = 12

COLORS = {
    "background": "#0B1220",
    "panel": "#111C2E",
    "panel_alt": "#17243A",
    "grid": "#34445D",
    "cell": "#1B2A41",
    "text": "#E5EDF8",
    "muted": "#91A2BA",
    "accent": "#60A5FA",
    "start": "#16A34A",
    "goal": "#D97706",
    "cleaned": "#0F766E",
    "current": "#7C3AED",
    "path": "#1D4ED8",
    "danger": "#DC2626",
}


class VacuumCleanerApp:

    def __init__(self, root):

        self.root = root
        self.root.title(
            "Vacuum Cleaner | Search Algorithm Simulator"
        )
        self.root.geometry("1180x790")
        self.root.minsize(1050, 720)
        self.root.configure(bg=COLORS["background"])

        self.algorithm = tk.StringVar(value="BFS")
        self.speed = tk.IntVar(value=350)
        self.depth_limit = tk.IntVar(value=10)

        # Simulated Annealing parameters
        self.initial_temperature = tk.DoubleVar(value=100.0)
        self.cooling_rate = tk.DoubleVar(value=0.95)

        self.start = None
        self.goal = None
        self.selection_mode = None

        self.actions = []
        self.current_step = 0
        self.current_position = None

        self.cleaned_cells = set()
        self.path_cells = set()

        self.is_playing = False
        self.after_id = None

        self._configure_styles()
        self._build_layout()
        self._draw_grid()
        self._update_mode_text()


    def _configure_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "TFrame",
            background=COLORS["background"]
        )

        style.configure(
            "Panel.TFrame",
            background=COLORS["panel"]
        )

        style.configure(
            "TLabel",
            background=COLORS["panel"],
            foreground=COLORS["text"],
            font=("Segoe UI", 10)
        )

        style.configure(
            "Muted.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 9)
        )

        style.configure(
            "Title.TLabel",
            background=COLORS["background"],
            foreground=COLORS["text"],
            font=("Segoe UI", 20, "bold")
        )

        style.configure(
            "Subtitle.TLabel",
            background=COLORS["background"],
            foreground=COLORS["muted"],
            font=("Segoe UI", 10)
        )

        style.configure(
            "Section.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["accent"],
            font=("Segoe UI", 11, "bold")
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(10, 8),
            background=COLORS["panel_alt"],
            foreground=COLORS["text"]
        )

        style.map(
            "TButton",
            background=[
                ("active", "#263A59"),
                ("disabled", "#263244")
            ],
            foreground=[
                ("disabled", "#718096")
            ]
        )

        style.configure(
            "Accent.TButton",
            background="#2563EB",
            foreground="white"
        )

        style.map(
            "Accent.TButton",
            background=[
                ("active", "#1D4ED8")
            ]
        )

        style.configure(
            "TCombobox",
            padding=6,
            fieldbackground=COLORS["panel_alt"],
            background=COLORS["panel_alt"],
            foreground=COLORS["text"]
        )

        style.configure(
            "Horizontal.TScale",
            background=COLORS["panel"]
        )


    def _build_layout(self):

        header = ttk.Frame(self.root)
        header.pack(
            fill="x",
            padx=24,
            pady=(18, 14)
        )

        ttk.Label(
            header,
            text="VACUUM CLEANER",
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text=(
                "Mô phỏng thuật toán"
            ),
            style="Subtitle.TLabel"
        ).pack(anchor="w", pady=(3, 0))

        body = ttk.Frame(self.root)

        body.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=(0, 20)
        )

        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        left = ttk.Frame(
            body,
            style="Panel.TFrame",
            padding=16
        )

        left.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 12)
        )

        right = ttk.Frame(
            body,
            style="Panel.TFrame",
            padding=16
        )

        right.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

       

        ttk.Label(
            left,
            text="ENVIRONMENT GRID · 6 × 6",
            style="Section.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            left,
            text=(
                "Chọn chế độ Start / Goal, "
                "sau đó nhấp vào một ô trên bản đồ."
            ),
            style="Muted.TLabel"
        ).pack(anchor="w", pady=(4, 12))

        self.canvas = tk.Canvas(
            left,
            width=COLS * CELL + PAD * 2,
            height=ROWS * CELL + PAD * 2,
            bg=COLORS["panel"],
            highlightthickness=0
        )

        self.canvas.pack(expand=True)

        self.canvas.bind(
            "<Button-1>",
            self._on_grid_click
        )

        # Legend
        legend = ttk.Frame(
            left,
            style="Panel.TFrame"
        )

        legend.pack(
            fill="x",
            pady=(12, 0)
        )

        self._legend_item(
            legend, COLORS["start"], "Start"
        )

        self._legend_item(
            legend, COLORS["goal"], "Goal"
        )

        self._legend_item(
            legend, COLORS["cleaned"], "Cleaned"
        )

        self._legend_item(
            legend, COLORS["current"], "Agent"
        )

        self._legend_item(
            legend, COLORS["path"], "Path"
        )

        ttk.Label(
            right,
            text="CONTROL CENTER",
            style="Section.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            right,
            text="Algorithm",
            style="Muted.TLabel"
        ).pack(anchor="w", pady=(12, 4))

        self.algorithm_box = ttk.Combobox(
            right,
            textvariable=self.algorithm,
            values=[
                "BFS",
                "DFS",
                "UCS",
                "DLS",
                "IDS",
                "GBFS",
                "A*",
                "RBFS",
                "Hill Climbing",
                "Simulated Annealing"
            ],
            state="readonly"
        )

        self.algorithm_box.pack(fill="x")

        self.algorithm_box.bind(
            "<<ComboboxSelected>>",
            self._on_algorithm_change
        )

        depth_row = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        depth_row.pack(
            fill="x",
            pady=(10, 0)
        )

        ttk.Label(
            depth_row,
            text="DLS depth limit",
            style="Muted.TLabel"
        ).pack(side="left")

        self.depth_spin = ttk.Spinbox(
            depth_row,
            from_=0,
            to=100,
            increment=1,
            textvariable=self.depth_limit,
            width=7
        )

        self.depth_spin.pack(side="right")


        sa_frame = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        sa_frame.pack(
            fill="x",
            pady=(8, 0)
        )

        ttk.Label(
            sa_frame,
            text="SA initial temperature",
            style="Muted.TLabel"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            pady=2
        )

        self.temperature_spin = ttk.Spinbox(
            sa_frame,
            from_=0.1,
            to=10000,
            increment=10,
            textvariable=self.initial_temperature,
            width=9
        )

        self.temperature_spin.grid(
            row=0,
            column=1,
            sticky="e",
            pady=2
        )

        ttk.Label(
            sa_frame,
            text="SA cooling rate (0-1)",
            style="Muted.TLabel"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            pady=2
        )

        self.cooling_spin = ttk.Spinbox(
            sa_frame,
            from_=0.01,
            to=0.999,
            increment=0.01,
            textvariable=self.cooling_rate,
            width=9
        )

        self.cooling_spin.grid(
            row=1,
            column=1,
            sticky="e",
            pady=2
        )

        sa_frame.columnconfigure(
            0,
            weight=1
        )

        select_row = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        select_row.pack(
            fill="x",
            pady=(10, 0)
        )

        self.start_btn = ttk.Button(
            select_row,
            text="Set Start",
            command=lambda: self._set_selection("start")
        )

        self.start_btn.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 5)
        )

        self.goal_btn = ttk.Button(
            select_row,
            text="Set Goal",
            command=lambda: self._set_selection("goal")
        )

        self.goal_btn.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(5, 0)
        )

        self.selection_label = ttk.Label(
            right,
            text="Start: chưa chọn  |  Goal: chưa chọn",
            style="Muted.TLabel"
        )

        self.selection_label.pack(
            anchor="w",
            pady=(9, 0)
        )

        self.run_btn = ttk.Button(
            right,
            text="RUN ALGORITHM",
            style="Accent.TButton",
            command=self._run_algorithm
        )

        self.run_btn.pack(
            fill="x",
            pady=(14, 6)
        )

        playback = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        playback.pack(fill="x")

        self.play_btn = ttk.Button(
            playback,
            text="▶ Play",
            command=self._play,
            state="disabled"
        )

        self.play_btn.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(0, 4)
        )

        self.pause_btn = ttk.Button(
            playback,
            text="Ⅱ Pause",
            command=self._pause,
            state="disabled"
        )

        self.pause_btn.pack(
            side="left",
            fill="x",
            expand=True,
            padx=4
        )

        self.step_btn = ttk.Button(
            playback,
            text="Step →",
            command=self._step,
            state="disabled"
        )

        self.step_btn.pack(
            side="left",
            fill="x",
            expand=True,
            padx=(4, 0)
        )

        ttk.Label(
            right,
            text="Animation speed",
            style="Muted.TLabel"
        ).pack(
            anchor="w",
            pady=(13, 2)
        )

        speed_row = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        speed_row.pack(fill="x")

        ttk.Scale(
            speed_row,
            from_=80,
            to=1000,
            variable=self.speed,
            orient="horizontal"
        ).pack(
            side="left",
            fill="x",
            expand=True
        )

        self.speed_value = ttk.Label(
            speed_row,
            text="350 ms",
            style="Muted.TLabel",
            width=8
        )

        self.speed_value.pack(
            side="right",
            padx=(8, 0)
        )

        self.speed.trace_add(
            "write",
            lambda *_: self.speed_value.config(
                text=f"{self.speed.get()} ms"
            )
        )

        ttk.Separator(right).pack(
            fill="x",
            pady=14
        )

        ttk.Label(
            right,
            text="ALGORITHM METRICS",
            style="Section.TLabel"
        ).pack(anchor="w")

        metrics = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        metrics.pack(
            fill="x",
            pady=(8, 0)
        )

        self.metric_vars = {}

        metric_items = [
            ("visited", "Explored / discovered"),
            ("movement", "Movement steps"),
            ("actions", "Total actions"),
            ("cost", "Path cost")
        ]

        for key, label in metric_items:

            line = ttk.Frame(
                metrics,
                style="Panel.TFrame"
            )

            line.pack(
                fill="x",
                pady=2
            )

            ttk.Label(
                line,
                text=label,
                style="Muted.TLabel"
            ).pack(side="left")

            var = tk.StringVar(value="—")

            self.metric_vars[key] = var

            ttk.Label(
                line,
                textvariable=var,
                font=("Segoe UI", 10, "bold")
            ).pack(side="right")

        ttk.Separator(right).pack(
            fill="x",
            pady=13
        )

        ttk.Label(
            right,
            text="ACTION TRACE",
            style="Section.TLabel"
        ).pack(anchor="w")

        self.trace = tk.Listbox(
            right,
            height=9,
            bg=COLORS["panel_alt"],
            fg=COLORS["text"],
            selectbackground="#1D4ED8",
            relief="flat",
            borderwidth=0,
            font=("Consolas", 9),
            activestyle="none",
            highlightthickness=0
        )

        self.trace.pack(
            fill="both",
            expand=True,
            pady=(8, 0)
        )

        footer = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        footer.pack(
            fill="x",
            pady=(12, 0)
        )

        self.status_var = tk.StringVar(
            value="Ready · Hãy chọn vị trí Start."
        )

        ttk.Label(
            footer,
            textvariable=self.status_var,
            wraplength=420
        ).pack(
            side="left",
            fill="x",
            expand=True
        )

        ttk.Button(
            footer,
            text="Reset",
            command=self._reset_all
        ).pack(
            side="right",
            padx=(8, 0)
        )

        ttk.Button(
            footer,
            text="Clear run",
            command=self._clear_run
        ).pack(side="right")


    def _legend_item(self, parent, color, text):

        item = ttk.Frame(
            parent,
            style="Panel.TFrame"
        )

        item.pack(
            side="left",
            padx=(0, 13)
        )

        swatch = tk.Canvas(
            item,
            width=11,
            height=11,
            bg=COLORS["panel"],
            highlightthickness=0
        )

        swatch.pack(
            side="left",
            padx=(0, 5)
        )

        swatch.create_rectangle(
            1, 1, 10, 10,
            fill=color,
            outline=color
        )

        ttk.Label(
            item,
            text=text,
            style="Muted.TLabel"
        ).pack(side="left")


    def _draw_grid(self):

        self.canvas.delete("all")

        for row in range(ROWS):

            for col in range(COLS):

                x1 = PAD + col * CELL + 3
                y1 = PAD + row * CELL + 3

                x2 = x1 + CELL - 6
                y2 = y1 + CELL - 6

                pos = (row, col)

                fill = COLORS["cell"]
                label = f"{row}, {col}"

                if pos in self.path_cells:
                    fill = COLORS["path"]

                if pos in self.cleaned_cells:
                    fill = COLORS["cleaned"]
                    label = "✓ CLEAN"

                if pos == self.start:
                    fill = COLORS["start"]
                    label = "START"

                if pos == self.goal:
                    fill = COLORS["goal"]
                    label = "GOAL"

                if pos == self.current_position:
                    fill = COLORS["current"]
                    label = "AGENT"

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill,
                    outline=COLORS["grid"],
                    width=1,
                    tags=(f"cell-{row}-{col}",)
                )

                self.canvas.create_text(
                    (x1 + x2) / 2,
                    (y1 + y2) / 2,
                    text=label,
                    fill="white",
                    font=(
                        "Segoe UI",
                        10,
                        "bold" if pos in (
                            self.start,
                            self.goal,
                            self.current_position
                        ) else "normal"
                    )
                )


    def _on_grid_click(self, event):

        if not self.selection_mode:

            self.status_var.set(
                "Chọn Set Start hoặc Set Goal trước khi nhấp vào bản đồ."
            )

            return

        col = int((event.x - PAD) // CELL)
        row = int((event.y - PAD) // CELL)

        if not (
            0 <= row < ROWS
            and 0 <= col < COLS
        ):
            return

        pos = (row, col)

        if (
            self.selection_mode == "goal"
            and pos == self.start
        ):

            self.status_var.set(
                "Start và Goal không được trùng nhau."
            )

            return

        if self.selection_mode == "start":
            self.start = pos

        else:
            self.goal = pos

        self.selection_mode = None

        self._update_selection_label()
        self._draw_grid()

        self.status_var.set(
            f"Đã chọn {pos}."
        )

    def _set_selection(self, mode):

        if (
            mode == "goal"
            and self.algorithm.get() in (
                "DFS", "DLS", "IDS"
            )
        ):

            self.status_var.set(
                "DFS duyệt toàn bộ môi trường, không cần Goal."
            )

            return

        self.selection_mode = mode

        self.status_var.set(
            f"Đang chọn {mode.upper()}: nhấp vào một ô trên bản đồ."
        )

    def _update_selection_label(self):

        start_text = (
            str(self.start)
            if self.start
            else "chưa chọn"
        )

        if self.goal:

            goal_text = str(self.goal)

        elif self.algorithm.get() in (
            "DFS", "DLS", "IDS"
        ):

            goal_text = "không dùng"

        else:

            goal_text = "chưa chọn"

        self.selection_label.config(
            text=f"Start: {start_text}  |  Goal: {goal_text}"
        )

    def _update_mode_text(self):

        algorithm = self.algorithm.get()

        is_clean_all = algorithm in (
            "DFS", "DLS", "IDS"
        )

        self.goal_btn.config(
            state="disabled" if is_clean_all else "normal"
        )

        self.depth_spin.config(
            state="normal" if algorithm == "DLS" else "disabled"
        )

        sa_state = (
            "normal"
            if algorithm == "Simulated Annealing"
            else "disabled"
        )

        self.temperature_spin.config(state=sa_state)
        self.cooling_spin.config(state=sa_state)

        self._update_selection_label()

        if algorithm == "DFS":

            message = (
                "DFS: chọn Start để duyệt và làm sạch toàn bộ ô."
            )

        elif algorithm == "DLS":

            message = (
                "DLS: chọn Start và thiết lập Depth Limit "
                "để làm sạch môi trường."
            )

        elif algorithm == "IDS":

            message = (
                "IDS: chọn Start để tăng dần giới hạn độ sâu "
                "và làm sạch môi trường."
            )

        elif algorithm == "Hill Climbing":

            message = (
                "Hill Climbing: chọn Start và Goal. "
                "Thuật toán chọn láng giềng tốt nhất."
            )

        elif algorithm == "Simulated Annealing":

            message = (
                "Simulated Annealing: chọn Start và Goal, "
                "sau đó cấu hình nhiệt độ."
            )

        else:

            message = f"{algorithm}: chọn Start và Goal."

        self.status_var.set(message)

    def _on_algorithm_change(self, _event=None):

        self._pause()
        self._clear_run()
        self._update_mode_text()

    def _run_algorithm(self):

        self._pause()

        algorithm = self.algorithm.get()

        if self.start is None:

            messagebox.showwarning(
                "Missing Start",
                "Hãy chọn vị trí Start trước."
            )

            return

        goal_algorithms = (
            "BFS",
            "UCS",
            "GBFS",
            "A*",
            "RBFS",
            "Hill Climbing",
            "Simulated Annealing"
        )

        if (
            algorithm in goal_algorithms
            and self.goal is None
        ):

            messagebox.showwarning(
                "Missing Goal",
                "Hãy chọn vị trí Goal trước."
            )

            return

        self._clear_run()

        try:

            if algorithm == "BFS":

                path, visited_count = bfs_with_stats(
                    self.start,
                    self.goal
                )

                if path is None:
                    raise ValueError(
                        "Không tìm thấy đường đi."
                    )

                self.actions = get_actions(path)
                self.path_cells = set(path)

                movement = len(path) - 1
                cost = movement

            elif algorithm == "UCS":

                path, cost, visited_count = ucs(
                    self.start,
                    self.goal
                )

                if path is None:
                    raise ValueError(
                        "Không tìm thấy đường đi."
                    )

                self.actions = ucs_get_actions(path)
                self.path_cells = set(path)

                movement = len(path) - 1


            elif algorithm == "GBFS":

                path, visited_count = gbfs_with_stats(
                    self.start,
                    self.goal
                )

                if path is None:
                    raise ValueError(
                        "GBFS không tìm thấy đường đi."
                    )

                self.actions = get_actions(path)
                self.path_cells = set(path)

                movement = len(path) - 1
                cost = movement

            elif algorithm == "A*":

                path, visited_count = astar_with_stats(
                    self.start,
                    self.goal
                )

                if path is None:
                    raise ValueError(
                        "A* không tìm thấy đường đi."
                    )

                self.actions = get_actions(path)
                self.path_cells = set(path)

                movement = len(path) - 1
                cost = movement

            elif algorithm == "RBFS":

                path, visited_count = rbfs_with_stats(
                    self.start,
                    self.goal
                )

                if path is None:
                    raise ValueError(
                        "RBFS không tìm thấy đường đi."
                    )

                self.actions = get_actions(path)
                self.path_cells = set(path)

                movement = len(path) - 1
                cost = movement

            elif algorithm == "Hill Climbing":

                path, visited_count = hill_climbing_with_stats(
                    self.start,
                    self.goal
                )

                if path is None:

                    raise ValueError(
                        "Hill Climbing bị mắc tại Local Optimum "
                        "hoặc không tìm thấy đường đi."
                    )

                self.actions = get_actions(path)
                self.path_cells = set(path)

                movement = len(path) - 1
                cost = movement

            elif algorithm == "Simulated Annealing":

                initial_temp = self.initial_temperature.get()
                cooling = self.cooling_rate.get()

                if initial_temp <= 0:

                    raise ValueError(
                        "Initial temperature phải lớn hơn 0."
                    )

                if not 0 < cooling < 1:

                    raise ValueError(
                        "Cooling rate phải nằm trong khoảng (0, 1)."
                    )

                path, visited_count = simulated_annealing_with_stats(
                    self.start,
                    self.goal,
                    initial_temperature=initial_temp,
                    cooling_rate=cooling
                )

                if path is None:

                    raise ValueError(
                        "Simulated Annealing chưa tìm được Goal. "
                        "Hãy tăng initial temperature "
                        "hoặc điều chỉnh cooling rate."
                    )

                self.actions = get_actions(path)
                self.path_cells = set(path)

                movement = len(path) - 1
                cost = movement

            elif algorithm == "DFS":

                result = dfs_clean_all(self.start)

                self.actions = result["actions"]

                self.path_cells = set(
                    tuple(p)
                    for p in result["cleaned_cells"]
                )

                visited_count = result["visited_count"]
                movement = result["movement_steps"]
                cost = "—"

            elif algorithm == "DLS":

                limit = self.depth_limit.get()

                if limit < 0:

                    raise ValueError(
                        "Depth Limit phải lớn hơn hoặc bằng 0."
                    )

                result = dls_clean_all(
                    self.start,
                    depth_limit=limit
                )

                self.actions = result["actions"]

                self.path_cells = set(
                    tuple(p)
                    for p in result["cleaned_cells"]
                )

                visited_count = result["visited_count"]
                movement = result["movement_steps"]
                cost = "—"


            elif algorithm == "IDS":

                result = ids_clean_all(self.start)

                self.actions = result["actions"]

                self.path_cells = set(
                    tuple(p)
                    for p in result["cleaned_cells"]
                )

                visited_count = result["visited_count"]
                movement = result["movement_steps"]
                cost = "—"

            else:

                raise ValueError(
                    "Thuật toán chưa được hỗ trợ."
                )

            self.current_position = self.start

            self.metric_vars["visited"].set(
                str(visited_count)
            )

            self.metric_vars["movement"].set(
                str(movement)
            )

            self.metric_vars["actions"].set(
                str(len(self.actions))
            )

            self.metric_vars["cost"].set(
                str(cost)
            )

            self.current_step = 0
            self.cleaned_cells.clear()

            self.trace.delete(0, "end")

            self._draw_grid()


            for i, action in enumerate(
                self.actions, 1
            ):

                pos = tuple(action["position"])

                self.trace.insert(
                    "end",
                    f"{i:03d}  {action['action']:<5}  {pos}"
                )

            self._set_playback_enabled(
                bool(self.actions)
            )


            if (
                algorithm == "DLS"
                and not result["success"]
            ):

                self.status_var.set(
                    f"DLS đạt Depth Limit = {result['depth_limit']}. "
                    f"Đã làm sạch {visited_count}/{ROWS * COLS} ô. "
                    f"Cutoff: {result['cutoff']}."
                )

            elif algorithm == "IDS":

                self.status_var.set(
                    f"IDS tìm thấy lời giải sau "
                    f"{result['total_iterations']} iterations. "
                    f"Depth limit cuối: {result['depth_limit']}."
                )

            else:

                self.status_var.set(
                    f"{algorithm} đã chạy xong. "
                    "Nhấn Play hoặc Step để xem mô phỏng."
                )

        except Exception as exc:

            messagebox.showerror(
                "Algorithm error",
                str(exc)
            )

            self.status_var.set(
                f"Lỗi: {exc}"
            )


    def _set_playback_enabled(self, enabled):

        state = (
            "normal"
            if enabled
            else "disabled"
        )

        self.play_btn.config(state=state)
        self.step_btn.config(state=state)

        self.pause_btn.config(
            state="normal"
            if self.is_playing
            else "disabled"
        )

    def _execute_next_action(self):

        if self.current_step >= len(self.actions):
            return False

        action = self.actions[self.current_step]

        pos = tuple(action["position"])

        self.current_position = pos

        if action["action"] == "SUCK":

            self.cleaned_cells.add(pos)

        self.trace.selection_clear(0, "end")

        self.trace.selection_set(
            self.current_step
        )

        self.trace.see(
            self.current_step
        )

        self.current_step += 1

        self._draw_grid()

        self.status_var.set(
            f"Step {self.current_step}/{len(self.actions)} "
            f"· {action['action']} tại {pos}"
        )

        if self.current_step >= len(self.actions):

            self.status_var.set(
                f"Hoàn tất mô phỏng · {len(self.actions)} actions."
            )

            self.is_playing = False

            self.play_btn.config(
                text="↻ Replay"
            )

            self.pause_btn.config(
                state="disabled"
            )

            return False

        return True

    def _step(self):

        self._pause()

        if not self.actions:
            return

        if self.current_step >= len(self.actions):

            self._restart_animation()

        self._execute_next_action()

    def _play(self):

        if not self.actions:
            return

        if self.current_step >= len(self.actions):

            self._restart_animation()

        if self.is_playing:
            return

        self.is_playing = True

        self.play_btn.config(
            state="disabled",
            text="Playing…"
        )

        self.pause_btn.config(
            state="normal"
        )

        self._tick()

    def _tick(self):

        if not self.is_playing:
            return

        if not self._execute_next_action():
            return

        self.after_id = self.root.after(
            max(30, int(self.speed.get())),
            self._tick
        )


    def _pause(self):

        self.is_playing = False

        if self.after_id is not None:

            self.root.after_cancel(
                self.after_id
            )

            self.after_id = None

        if hasattr(self, "play_btn"):

            self.play_btn.config(
                state=(
                    "normal"
                    if self.actions
                    else "disabled"
                ),
                text="▶ Play"
            )

            self.pause_btn.config(
                state="disabled"
            )

    def _restart_animation(self):

        self.current_step = 0
        self.current_position = self.start

        self.cleaned_cells.clear()

        self.trace.selection_clear(0, "end")

        self._draw_grid()


    def _clear_run(self):

        self._pause()

        self.actions = []
        self.current_step = 0

        self.current_position = self.start

        self.cleaned_cells.clear()
        self.path_cells.clear()

        for var in self.metric_vars.values():
            var.set("—")

        self.trace.delete(0, "end")

        self.play_btn.config(
            text="▶ Play",
            state="disabled"
        )

        self.step_btn.config(
            state="disabled"
        )

        self.pause_btn.config(
            state="disabled"
        )

        self._draw_grid()

    def _reset_all(self):

        self._clear_run()

        self.start = None
        self.goal = None

        self.selection_mode = None
        self.current_position = None

        self._update_selection_label()
        self._draw_grid()

        self.status_var.set(
            "Đã reset môi trường. Hãy chọn Start."
        )


if __name__ == "__main__":

    root = tk.Tk()

    app = VacuumCleanerApp(root)

    root.mainloop()
