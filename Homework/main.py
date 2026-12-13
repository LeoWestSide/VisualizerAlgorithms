import tkinter as tk
from tkinter import ttk, messagebox

from algorithms.bfs import bfs_with_stats, get_actions
from algorithms.gbfs import gbfs_with_stats
from algorithms.astar import astar_with_stats
from algorithms.rbfs import rbfs_with_stats
from algorithms.hill_climbing import hill_climbing_with_stats
from algorithms.sa import simulated_annealing_with_stats


ROWS = 6
COLS = 6
CELL = 76
PAD = 10

COLORS = {
    "bg": "#0B1220",
    "panel": "#111C2E",
    "card": "#17243A",
    "cell": "#1E2D45",
    "grid": "#34445D",
    "text": "#E5EDF8",
    "muted": "#91A2BA",
    "accent": "#3B82F6",
    "start": "#16A34A",
    "goal": "#D97706",
    "agent": "#7C3AED",
    "visited": "#2563EB",
    "path": "#0F766E",
    "beam": "#9333EA",
    "danger": "#DC2626",
}

DIRECTIONS = [
    (-1, 0, "UP"),
    (1, 0, "DOWN"),
    (0, -1, "LEFT"),
    (0, 1, "RIGHT")
]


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


class VacuumCleanerApp:

    def __init__(self, root):

        self.root = root
        self.root.title("Vacuum Cleaner | Search Visualizer")
        self.root.geometry("1120x780")
        self.root.minsize(1000, 700)
        self.root.configure(bg=COLORS["bg"])

        self.algorithm = tk.StringVar(value="BFS")

        self.beam_width = tk.IntVar(value=3)
        self.temperature = tk.DoubleVar(value=100.0)
        self.cooling_rate = tk.DoubleVar(value=0.95)

        self.speed = tk.IntVar(value=300)

        self.start = None
        self.goal = None
        self.selecting = None

        self.path = []
        self.actions = []

        self.expanded_order = []
        self.beam_history = []

        self.frames = []
        self.current_step = 0

        self.visited_cells = set()
        self.path_cells = set()
        self.beam_cells = set()

        self.current_position = None

        self.is_playing = False
        self.after_id = None

        self._configure_styles()
        self._build_ui()
        self._draw_grid()

    def _configure_styles(self):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            ".",
            font=("Segoe UI", 9)
        )

        style.configure(
            "TFrame",
            background=COLORS["bg"]
        )

        style.configure(
            "Panel.TFrame",
            background=COLORS["panel"]
        )

        style.configure(
            "TLabel",
            background=COLORS["panel"],
            foreground=COLORS["text"]
        )

        style.configure(
            "Muted.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["muted"]
        )

        style.configure(
            "Title.TLabel",
            background=COLORS["bg"],
            foreground=COLORS["text"],
            font=("Segoe UI", 21, "bold")
        )

        style.configure(
            "Section.TLabel",
            background=COLORS["panel"],
            foreground=COLORS["accent"],
            font=("Segoe UI", 10, "bold")
        )

        style.configure(
            "TButton",
            padding=7,
            background=COLORS["card"],
            foreground=COLORS["text"],
            font=("Segoe UI", 9, "bold")
        )

        style.map(
            "TButton",
            background=[
                ("active", "#304766"),
                ("disabled", "#263244")
            ]
        )

        style.configure(
            "Accent.TButton",
            background=COLORS["accent"],
            foreground="white"
        )

        style.configure(
            "TCombobox",
            fieldbackground=COLORS["card"],
            background=COLORS["card"],
            foreground=COLORS["text"]
        )

    def _build_ui(self):

        header = ttk.Frame(self.root)
        header.pack(fill="x", padx=22, pady=(16, 12))

        ttk.Label(
            header,
            text="VACUUM CLEANER",
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text="SEARCH ALGORITHM VISUALIZATION · 6 × 6",
            style="Muted.TLabel"
        ).pack(anchor="w")

        body = ttk.Frame(self.root)
        body.pack(fill="both", expand=True, padx=22, pady=(0, 18))

        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        left = ttk.Frame(
            body,
            style="Panel.TFrame",
            padding=15
        )

        left.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 12)
        )

        ttk.Label(
            left,
            text="ENVIRONMENT",
            style="Section.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            left,
            text="Select Start and Goal directly on the grid.",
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

        selection = ttk.Frame(
            left,
            style="Panel.TFrame"
        )

        selection.pack(fill="x", pady=(12, 0))

        ttk.Button(
            selection,
            text="Set Start",
            command=lambda: self._set_selection("start")
        ).pack(side="left", expand=True, fill="x", padx=(0, 4))

        ttk.Button(
            selection,
            text="Set Goal",
            command=lambda: self._set_selection("goal")
        ).pack(side="left", expand=True, fill="x", padx=4)

        ttk.Button(
            selection,
            text="Clear",
            command=self._reset_environment
        ).pack(side="left", expand=True, fill="x", padx=(4, 0))

        self.position_label = ttk.Label(
            left,
            text="Start: —    Goal: —",
            style="Muted.TLabel"
        )

        self.position_label.pack(
            anchor="w",
            pady=(10, 0)
        )

        right = ttk.Frame(
            body,
            style="Panel.TFrame",
            padding=15
        )

        right.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        ttk.Label(
            right,
            text="ALGORITHM SELECTION",
            style="Section.TLabel"
        ).pack(anchor="w")

        self._build_algorithm_group(
            right,
            "01 · UNINFORMED SEARCH",
            ["BFS", "DFS"]
        )

        self._build_algorithm_group(
            right,
            "02 · INFORMED SEARCH",
            ["GBFS", "A*", "RBFS"]
        )

        self._build_algorithm_group(
            right,
            "03 · LOCAL SEARCH",
            [
                "Hill Climbing",
                "Simulated Annealing",
                "Local Beam Search"
            ]
        )

        ttk.Separator(right).pack(fill="x", pady=10)

        ttk.Label(
            right,
            text="PARAMETERS",
            style="Section.TLabel"
        ).pack(anchor="w")

        self.parameter_frame = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        self.parameter_frame.pack(
            fill="x",
            pady=(8, 0)
        )

        self._update_parameters()

        ttk.Separator(right).pack(fill="x", pady=12)

        ttk.Label(
            right,
            text="VISUALIZATION",
            style="Section.TLabel"
        ).pack(anchor="w")

        controls = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        controls.pack(fill="x", pady=(8, 0))

        self.run_button = ttk.Button(
            controls,
            text="▶ Run",
            style="Accent.TButton",
            command=self._run_algorithm
        )

        self.run_button.grid(
            row=0, column=0, sticky="ew", padx=2, pady=2
        )

        self.pause_button = ttk.Button(
            controls,
            text="Ⅱ Pause",
            command=self._pause
        )

        self.pause_button.grid(
            row=0, column=1, sticky="ew", padx=2, pady=2
        )

        self.step_button = ttk.Button(
            controls,
            text="Step →",
            command=self._step
        )

        self.step_button.grid(
            row=1, column=0, sticky="ew", padx=2, pady=2
        )

        self.reset_button = ttk.Button(
            controls,
            text="↻ Replay",
            command=self._replay
        )

        self.reset_button.grid(
            row=1, column=1, sticky="ew", padx=2, pady=2
        )

        controls.columnconfigure(0, weight=1)
        controls.columnconfigure(1, weight=1)

        ttk.Label(
            right,
            text="Animation Speed",
            style="Muted.TLabel"
        ).pack(anchor="w", pady=(10, 3))

        ttk.Scale(
            right,
            from_=50,
            to=1000,
            variable=self.speed,
            orient="horizontal"
        ).pack(fill="x")

        self.progress_label = ttk.Label(
            right,
            text="Progress: 0 / 0",
            style="Muted.TLabel"
        )

        self.progress_label.pack(
            anchor="w",
            pady=(10, 3)
        )

        self.progress = ttk.Progressbar(
            right,
            mode="determinate",
            maximum=100
        )

        self.progress.pack(fill="x")

        ttk.Separator(right).pack(fill="x", pady=12)

        ttk.Label(
            right,
            text="SEARCH METRICS",
            style="Section.TLabel"
        ).pack(anchor="w")

        metrics = ttk.Frame(
            right,
            style="Panel.TFrame"
        )

        metrics.pack(fill="x", pady=(8, 0))

        self.metric_vars = {}

        for key, label in [
            ("visited", "Visited Nodes"),
            ("movement", "Movement Steps"),
            ("actions", "Total Actions")
        ]:

            line = ttk.Frame(
                metrics,
                style="Panel.TFrame"
            )

            line.pack(fill="x", pady=3)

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

        ttk.Separator(right).pack(fill="x", pady=12)

        ttk.Label(
            right,
            text="CURRENT ACTION",
            style="Section.TLabel"
        ).pack(anchor="w")

        self.action_label = ttk.Label(
            right,
            text="Waiting for simulation...",
            style="Muted.TLabel",
            wraplength=350
        )

        self.action_label.pack(
            anchor="w",
            pady=(8, 0)
        )

        self.status = ttk.Label(
            right,
            text="Ready. Select Start and Goal.",
            style="Muted.TLabel",
            wraplength=350
        )

        self.status.pack(
            anchor="w",
            side="bottom",
            pady=(15, 0)
        )

    def _build_algorithm_group(self, parent, title, algorithms):

        group = ttk.LabelFrame(
            parent,
            text=title,
            padding=7
        )

        group.pack(fill="x", pady=(9, 0))

        for algorithm in algorithms:

            button = ttk.Radiobutton(
                group,
                text=algorithm,
                value=algorithm,
                variable=self.algorithm,
                command=self._on_algorithm_change
            )

            button.pack(
                anchor="w",
                pady=3
            )

    def _update_parameters(self):

        for widget in self.parameter_frame.winfo_children():
            widget.destroy()

        algorithm = self.algorithm.get()

        if algorithm == "Local Beam Search":

            self._add_parameter(
                "Beam Width (K)",
                self.beam_width,
                1,
                36,
                1
            )

        elif algorithm == "Simulated Annealing":

            self._add_parameter(
                "Initial Temperature",
                self.temperature,
                0.1,
                10000,
                10
            )

            self._add_parameter(
                "Cooling Rate",
                self.cooling_rate,
                0.01,
                0.999,
                0.01
            )

        else:

            ttk.Label(
                self.parameter_frame,
                text="No additional parameters required.",
                style="Muted.TLabel"
            ).pack(anchor="w")

    def _add_parameter(self, label, variable, minimum, maximum, increment):

        row = ttk.Frame(
            self.parameter_frame,
            style="Panel.TFrame"
        )

        row.pack(fill="x", pady=3)

        ttk.Label(
            row,
            text=label,
            style="Muted.TLabel"
        ).pack(side="left")

        ttk.Spinbox(
            row,
            from_=minimum,
            to=maximum,
            increment=increment,
            textvariable=variable,
            width=9
        ).pack(side="right")

    def _on_algorithm_change(self):

        self._pause()
        self._clear_run()
        self._update_parameters()

        self.status.config(
            text=f"Selected algorithm: {self.algorithm.get()}"
        )

    def _set_selection(self, mode):

        self.selecting = mode

        self.status.config(
            text=f"Select {mode.upper()} on the grid."
        )

    def _on_grid_click(self, event):

        if self.selecting is None:
            return

        col = int((event.x - PAD) // CELL)
        row = int((event.y - PAD) // CELL)

        if not (
            0 <= row < ROWS
            and 0 <= col < COLS
        ):
            return

        position = (row, col)

        if (
            self.selecting == "goal"
            and position == self.start
        ):
            messagebox.showwarning(
                "Invalid Position",
                "Start and Goal cannot be the same."
            )
            return

        if (
            self.selecting == "start"
            and position == self.goal
        ):
            messagebox.showwarning(
                "Invalid Position",
                "Start and Goal cannot be the same."
            )
            return

        if self.selecting == "start":
            self.start = position
        else:
            self.goal = position

        self.selecting = None

        self._clear_run()
        self._update_position_label()
        self._draw_grid()

    def _update_position_label(self):

        start = self.start if self.start is not None else "—"
        goal = self.goal if self.goal is not None else "—"

        self.position_label.config(
            text=f"Start: {start}    Goal: {goal}"
        )

    def _draw_grid(self):

        self.canvas.delete("all")

        for row in range(ROWS):

            for col in range(COLS):

                position = (row, col)

                x1 = PAD + col * CELL + 3
                y1 = PAD + row * CELL + 3

                x2 = x1 + CELL - 6
                y2 = y1 + CELL - 6

                fill = COLORS["cell"]
                label = f"{row}, {col}"

                if position in self.visited_cells:
                    fill = COLORS["visited"]

                if position in self.beam_cells:
                    fill = COLORS["beam"]
                    label = "BEAM"

                if position in self.path_cells:
                    fill = COLORS["path"]

                if position == self.start:
                    fill = COLORS["start"]
                    label = "START"

                if position == self.goal:
                    fill = COLORS["goal"]
                    label = "GOAL"

                if position == self.current_position:
                    fill = COLORS["agent"]
                    label = "AGENT"

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill,
                    outline=COLORS["grid"],
                    width=1
                )

                self.canvas.create_text(
                    (x1 + x2) / 2,
                    (y1 + y2) / 2,
                    text=label,
                    fill="white",
                    font=("Segoe UI", 9, "bold")
                )

    def _run_algorithm(self):

        self._pause()

        if self.start is None or self.goal is None:

            messagebox.showwarning(
                "Missing Position",
                "Please select both Start and Goal."
            )

            return

        self._clear_run()

        algorithm = self.algorithm.get()

        try:

            if algorithm == "BFS":

                path, visited_count = bfs_with_stats(
                    self.start,
                    self.goal
                )

                expanded = []

            elif algorithm == "GBFS":

                path, visited_count = gbfs_with_stats(
                    self.start,
                    self.goal
                )

                expanded = []

            elif algorithm == "A*":

                path, visited_count = astar_with_stats(
                    self.start,
                    self.goal
                )

                expanded = []

            elif algorithm == "RBFS":

                path, visited_count = rbfs_with_stats(
                    self.start,
                    self.goal
                )

                expanded = []

            elif algorithm == "Hill Climbing":

                path, visited_count = hill_climbing_with_stats(
                    self.start,
                    self.goal
                )

                expanded = []

            elif algorithm == "Simulated Annealing":

                temp = self.temperature.get()
                cooling = self.cooling_rate.get()

                if temp <= 0:
                    raise ValueError(
                        "Temperature must be greater than 0."
                    )

                if not 0 < cooling < 1:
                    raise ValueError(
                        "Cooling rate must be between 0 and 1."
                    )

                path, visited_count = simulated_annealing_with_stats(
                    self.start,
                    self.goal,
                    initial_temperature=temp,
                    cooling_rate=cooling
                )

                expanded = []

            elif algorithm == "Local Beam Search":

                path, visited_count, expanded, beam_history = (
                    local_beam_search(
                        self.start,
                        self.goal,
                        beam_width=self.beam_width.get()
                    )
                )

                self.beam_history = beam_history

            elif algorithm == "DFS":

                raise ValueError(
                    "DFS module hiện tại của bạn là phiên bản Clean All. "
                    "Cần tạo DFS Start → Goal để dùng trong giao diện này."
                )

            if path is None:

                raise ValueError(
                    f"{algorithm} could not find a path."
                )

            self.path = [tuple(p) for p in path]
            self.path_cells = set(self.path)

            self.actions = get_actions(self.path)

            self.expanded_order = expanded

            self._build_frames()

            movement = len(self.path) - 1

            self.metric_vars["visited"].set(
                str(visited_count)
            )

            self.metric_vars["movement"].set(
                str(movement)
            )

            self.metric_vars["actions"].set(
                str(len(self.actions))
            )

            self.current_position = self.start

            self._draw_grid()

            self.status.config(
                text=f"{algorithm} completed. Ready to visualize."
            )

            self.action_label.config(
                text=f"Path found: {len(self.path)} nodes."
            )

        except Exception as exc:

            messagebox.showerror(
                "Algorithm Error",
                str(exc)
            )

            self.status.config(text=str(exc))

    def _build_frames(self):

        self.frames = []

        if self.algorithm.get() == "Local Beam Search":

            for i, position in enumerate(self.expanded_order):

                beam = []

                if i < len(self.beam_history):
                    beam = self.beam_history[i]

                self.frames.append({
                    "type": "expand",
                    "position": position,
                    "beam": set(beam)
                })

        for action in self.actions:

            self.frames.append({
                "type": "action",
                "action": action
            })

        self.current_step = 0

        self.visited_cells.clear()
        self.beam_cells.clear()

    def _execute_frame(self):

        if self.current_step >= len(self.frames):
            return False

        frame = self.frames[self.current_step]

        if frame["type"] == "expand":

            position = frame["position"]

            self.visited_cells.add(position)
            self.beam_cells = frame["beam"]

            self.current_position = position

            self.action_label.config(
                text=f"Expanding node: {position}"
            )

        else:

            action = frame["action"]

            position = tuple(action["position"])

            self.current_position = position

            self.action_label.config(
                text=f"{action['action']} → {position}"
            )

        self.current_step += 1

        total = len(self.frames)

        percentage = (
            self.current_step / total * 100
            if total else 0
        )

        self.progress["value"] = percentage

        self.progress_label.config(
            text=f"Progress: {self.current_step} / {total}"
        )

        self._draw_grid()

        if self.current_step >= total:

            self._finish_animation()
            return False

        return True

    def _step(self):

        self._pause()

        if not self.frames:
            return

        if self.current_step >= len(self.frames):
            self._replay()

        self._execute_frame()

    def _play(self):

        if not self.frames:
            return

        if self.current_step >= len(self.frames):
            self._replay()

        if self.is_playing:
            return

        self.is_playing = True
        self._tick()

    def _tick(self):

        if not self.is_playing:
            return

        if not self._execute_frame():
            return

        self.after_id = self.root.after(
            max(30, self.speed.get()),
            self._tick
        )

    def _pause(self):

        self.is_playing = False

        if self.after_id is not None:

            self.root.after_cancel(self.after_id)
            self.after_id = None

    def _replay(self):

        self._pause()

        self.current_step = 0

        self.visited_cells.clear()
        self.beam_cells.clear()

        self.current_position = self.start

        self.progress["value"] = 0

        self.progress_label.config(
            text=f"Progress: 0 / {len(self.frames)}"
        )

        self._draw_grid()

    def _finish_animation(self):

        self.is_playing = False

        self.beam_cells.clear()

        self.current_position = self.goal

        self.status.config(
            text="Simulation completed successfully."
        )

        self.action_label.config(
            text="Goal reached!"
        )

        self._draw_grid()

    def _clear_run(self):

        self._pause()

        self.path = []
        self.actions = []

        self.expanded_order = []
        self.beam_history = []

        self.frames = []
        self.current_step = 0

        self.visited_cells.clear()
        self.path_cells.clear()
        self.beam_cells.clear()

        self.current_position = self.start

        for var in self.metric_vars.values():
            var.set("—")

        self.progress["value"] = 0
        self.progress_label.config(text="Progress: 0 / 0")

        self.action_label.config(
            text="Waiting for simulation..."
        )

        self._draw_grid()

    def _reset_environment(self):

        self._clear_run()

        self.start = None
        self.goal = None
        self.selecting = None

        self.current_position = None

        self._update_position_label()
        self._draw_grid()

        self.status.config(
            text="Environment cleared."
        )


if __name__ == "__main__":

    root = tk.Tk()

    app = VacuumCleanerApp(root)

    root.mainloop()