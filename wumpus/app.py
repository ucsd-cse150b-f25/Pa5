"""
Wumpus World GUI - A visual interface for the Wumpus World AI assignment.
"""
import tkinter as tk
from tkinter import messagebox
from . import ai
import random

GRID_SIZE = 4
CELL_SIZE = 120

# Color scheme
COLORS = {
    "bg": "#1a1a2e",
    "cell_light": "#16213e",
    "cell_dark": "#0f3460",
    "cell_visited": "#1a3a5c",
    "cell_safe": "#1e5128",
    "cell_danger": "#5c1a1a",
    "border": "#e94560",
    "text": "#eaeaea",
    "text_dim": "#888888",
    "gold": "#ffd700",
    "agent": "#00ff88",
    "pit": "#4a0000",
    "wumpus": "#ff4444",
    "breeze": "#87ceeb",
    "stench": "#90ee90",
    "button_bg": "#e94560",
    "button_fg": "#000000",
}


def adjacent(grid_size: int, row: int, col: int):
    """Yield the 4-neighborhood cells within bounds."""
    for d_row, d_col in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        next_row, next_col = row + d_row, col + d_col
        if 0 <= next_row < grid_size and 0 <= next_col < grid_size:
            yield next_row, next_col


def generate_world(grid_size: int = GRID_SIZE, pit_probability: float = 0.15):
    """Generate a legal Wumpus world with safe start/goal and canonical percept rules."""
    start_cell = (0, 0)
    goal_cell = (grid_size - 1, grid_size - 1)

    # Get neighbors of start to exclude from wumpus placement
    start_neighbors = set(adjacent(grid_size, *start_cell))

    # Place Wumpus - exclude start, goal, AND neighbors of start
    candidate_cells = [
        (r, c)
        for r in range(grid_size)
        for c in range(grid_size)
        if (r, c) not in [start_cell, goal_cell] and (r, c) not in start_neighbors
    ]
    wumpus_cell = random.choice(candidate_cells)

    # Place pits
    pit_cells = set()
    for r in range(grid_size):
        for c in range(grid_size):
            if (r, c) in [start_cell, goal_cell, wumpus_cell]:
                continue
            if random.random() < pit_probability:
                pit_cells.add((r, c))

    # Clear neighbors of the start for playability
    for nbr in adjacent(grid_size, *start_cell):
        pit_cells.discard(nbr)

    return {
        "n": grid_size,
        "pits": pit_cells,
        "wumpus": wumpus_cell,
        "gold": goal_cell,
        "start": start_cell,
    }


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Wumpus World - AI Logic Agent")
        self.root.configure(bg=COLORS["bg"])

        self.world = generate_world(GRID_SIZE)
        self.kb = ai.KB(self.world["n"])
        self.agent_cell = list(self.world["start"])
        self.visited_cells = set([tuple(self.agent_cell)])
        self.game_over = False
        self.exploring = False
        self.show_dangers = False  # Toggle to reveal pits/wumpus when adjacent

        self._build_ui()
        self.tell_current()
        self.draw()

        # Lock layout
        root.update_idletasks()
        root.minsize(root.winfo_width(), root.winfo_height())
        root.resizable(False, False)

    def _build_ui(self):
        # Main container
        main_frame = tk.Frame(self.root, bg=COLORS["bg"])
        main_frame.pack(padx=15, pady=15)

        # Title
        title = tk.Label(
            main_frame,
            text="WUMPUS WORLD",
            font=("Helvetica", 24, "bold"),
            fg=COLORS["border"],
            bg=COLORS["bg"],
        )
        title.pack(pady=(0, 10))

        # Status bar
        self.status_text = tk.StringVar(
            value="Navigate with arrow keys or buttons. Find the gold!"
        )
        status = tk.Label(
            main_frame,
            textvariable=self.status_text,
            font=("Helvetica", 11),
            fg=COLORS["border"],
            bg=COLORS["bg"],
            wraplength=GRID_SIZE * CELL_SIZE,
        )
        status.pack(pady=(0, 10))

        # Game area frame
        game_frame = tk.Frame(main_frame, bg=COLORS["bg"])
        game_frame.pack()

        # Canvas for the board
        canvas_frame = tk.Frame(game_frame, bg=COLORS["border"], padx=3, pady=3)
        canvas_frame.pack(side="left")

        self.canvas = tk.Canvas(
            canvas_frame,
            width=GRID_SIZE * CELL_SIZE,
            height=GRID_SIZE * CELL_SIZE,
            bg=COLORS["bg"],
            highlightthickness=0,
        )
        self.canvas.pack()

        # Right panel for controls and legend
        right_panel = tk.Frame(game_frame, bg=COLORS["bg"])
        right_panel.pack(side="left", padx=(15, 0), fill="y")

        # Controls section
        controls_label = tk.Label(
            right_panel,
            text="CONTROLS",
            font=("Helvetica", 12, "bold"),
            fg=COLORS["border"],
            bg=COLORS["bg"],
        )
        controls_label.pack(pady=(0, 8))

        # Direction pad
        dpad_frame = tk.Frame(right_panel, bg=COLORS["bg"])
        dpad_frame.pack(pady=(0, 15))

        btn_style = {"width": 3, "font": ("Helvetica", 14, "bold")}

        tk.Button(
            dpad_frame,
            text="^",
            command=lambda: self.move(-1, 0),
            bg=COLORS["cell_dark"],
            fg="#000000",
            **btn_style,
        ).grid(row=0, column=1, padx=2, pady=2)
        tk.Button(
            dpad_frame,
            text="<",
            command=lambda: self.move(0, -1),
            bg=COLORS["cell_dark"],
            fg="#000000",
            **btn_style,
        ).grid(row=1, column=0, padx=2, pady=2)
        tk.Button(
            dpad_frame,
            text=">",
            command=lambda: self.move(0, 1),
            bg=COLORS["cell_dark"],
            fg="#000000",
            **btn_style,
        ).grid(row=1, column=2, padx=2, pady=2)
        tk.Button(
            dpad_frame,
            text="v",
            command=lambda: self.move(1, 0),
            bg=COLORS["cell_dark"],
            fg="#000000",
            **btn_style,
        ).grid(row=2, column=1, padx=2, pady=2)

        # Action buttons
        action_style = {"width": 12, "font": ("Helvetica", 10, "bold"), "pady": 5}

        tk.Button(
            right_panel,
            text="AI Step",
            command=self.step_ai,
            bg=COLORS["button_bg"],
            fg=COLORS["button_fg"],
            **action_style,
        ).pack(pady=3)

        tk.Button(
            right_panel,
            text="AI Explore",
            command=self.explore_ai,
            bg=COLORS["button_bg"],
            fg=COLORS["button_fg"],
            **action_style,
        ).pack(pady=3)

        tk.Button(
            right_panel,
            text="New World",
            command=self.new_world,
            bg=COLORS["cell_dark"],
            fg="#000000",
            **action_style,
        ).pack(pady=3)

        self.danger_btn = tk.Button(
            right_panel,
            text="Show Traps",
            command=self.toggle_dangers,
            bg=COLORS["cell_dark"],
            fg="#000000",
            **action_style,
        )
        self.danger_btn.pack(pady=3)

        # Legend
        legend_label = tk.Label(
            right_panel,
            text="LEGEND",
            font=("Helvetica", 12, "bold"),
            fg=COLORS["border"],
            bg=COLORS["bg"],
        )
        legend_label.pack(pady=(20, 8))

        legend_items = [
            ("A", COLORS["agent"], "Agent"),
            ("G", COLORS["gold"], "Gold"),
            ("B", COLORS["breeze"], "Breeze"),
            ("S", COLORS["stench"], "Stench"),
            ("P", COLORS["wumpus"], "Pit"),
            ("W", COLORS["wumpus"], "Wumpus"),
        ]

        for symbol, color, label in legend_items:
            item_frame = tk.Frame(right_panel, bg=COLORS["bg"])
            item_frame.pack(anchor="w", pady=1)
            tk.Label(
                item_frame,
                text=symbol,
                font=("Helvetica", 11, "bold"),
                fg=color,
                bg=COLORS["bg"],
                width=2,
            ).pack(side="left")
            tk.Label(
                item_frame,
                text=f"= {label}",
                font=("Helvetica", 10),
                fg=COLORS["text_dim"],
                bg=COLORS["bg"],
            ).pack(side="left")

        # Keyboard bindings
        self.root.bind("<Up>", lambda _: self.move(-1, 0))
        self.root.bind("<Down>", lambda _: self.move(1, 0))
        self.root.bind("<Left>", lambda _: self.move(0, -1))
        self.root.bind("<Right>", lambda _: self.move(0, 1))

    def toggle_dangers(self):
        self.show_dangers = not self.show_dangers
        self.danger_btn.config(text="Hide Traps" if self.show_dangers else "Show Traps")
        self.draw()

    def new_world(self):
        self.world = generate_world(GRID_SIZE)
        self.kb = ai.KB(self.world["n"])
        self.agent_cell = list(self.world["start"])
        self.visited_cells = set([tuple(self.agent_cell)])
        self.game_over = False
        self.exploring = False
        self.status_text.set("New world generated. KB reset.")
        self.tell_current()
        self.draw()

    def percepts_at(self, cell):
        row, col = cell
        grid_size = self.world["n"]
        wumpus_cell = self.world["wumpus"]
        breeze = any(nbr in self.world["pits"] for nbr in adjacent(grid_size, row, col))
        stench = any(nbr == wumpus_cell for nbr in adjacent(grid_size, row, col))
        return {"breeze": breeze, "stench": stench}

    def tell_current(self):
        self.kb.tell(tuple(self.agent_cell), self.percepts_at(tuple(self.agent_cell)))

    def move(self, d_row: int, d_col: int):
        if self.game_over:
            self.status_text.set("Game over! Click 'New World' to restart.")
            return
        grid_size = self.world["n"]
        row, col = self.agent_cell
        next_row, next_col = row + d_row, col + d_col
        if 0 <= next_row < grid_size and 0 <= next_col < grid_size:
            self.agent_cell = [next_row, next_col]
            self.visited_cells.add((next_row, next_col))
            if (next_row, next_col) == self.world["gold"]:
                self.status_text.set("Victory! You found the gold!")
                self.game_over = True
                self.show_dangers = True
            elif (next_row, next_col) in self.world["pits"]:
                self.status_text.set("You fell into a pit! Game over.")
                self.game_over = True
                self.show_dangers = True
            elif (next_row, next_col) == self.world["wumpus"]:
                self.status_text.set("The Wumpus got you! Game over.")
                self.game_over = True
                self.show_dangers = True
            else:
                percepts = self.percepts_at((next_row, next_col))
                msg = "Moved. "
                if percepts["breeze"]:
                    msg += "You feel a breeze... "
                if percepts["stench"]:
                    msg += "You smell a stench... "
                if not percepts["breeze"] and not percepts["stench"]:
                    msg += "All clear here."
                self.status_text.set(msg)
            self.tell_current()
            self.draw()

    def step_ai(self):
        if self.game_over:
            self.status_text.set("Game over! Click 'New World' to restart.")
            return
        try:
            next_cell = ai.choose_safe_move(self.kb, tuple(self.agent_cell))
        except NotImplementedError:
            messagebox.showinfo(
                "AI Not Implemented", "Implement KB/choose_safe_move in ai.py"
            )
            return
        if next_cell is None:
            self.status_text.set("AI: No safe moves available.")
            return
        d_row = next_cell[0] - self.agent_cell[0]
        d_col = next_cell[1] - self.agent_cell[1]
        self.move(d_row, d_col)

    def explore_ai(self):
        if self.game_over:
            self.status_text.set("Game over! Click 'New World' to restart.")
            return
        if self.exploring:
            return
        self.exploring = True

        def tick():
            if self.game_over:
                self.exploring = False
                return
            next_cell = ai.choose_safe_move(self.kb, tuple(self.agent_cell))
            if next_cell is None:
                self.status_text.set("AI: Exploration complete. No more safe cells.")
                self.exploring = False
                return
            d_row = next_cell[0] - self.agent_cell[0]
            d_col = next_cell[1] - self.agent_cell[1]
            self.move(d_row, d_col)
            self.root.after(200, tick)

        tick()

    def draw(self):
        self.canvas.delete("all")
        grid_size = self.world["n"]

        for row in range(grid_size):
            for col in range(grid_size):
                x0, y0 = col * CELL_SIZE, row * CELL_SIZE
                x1, y1 = x0 + CELL_SIZE, y0 + CELL_SIZE
                cx, cy = x0 + CELL_SIZE // 2, y0 + CELL_SIZE // 2

                # Determine cell color
                cell = (row, col)
                if cell in self.visited_cells:
                    fill = COLORS["cell_visited"]
                else:
                    fill = COLORS["cell_dark"]

                # Draw cell
                self.canvas.create_rectangle(
                    x0 + 2,
                    y0 + 2,
                    x1 - 2,
                    y1 - 2,
                    fill=fill,
                    outline=COLORS["border"],
                    width=1,
                )

                # Draw percepts for visited cells
                if cell in self.visited_cells:
                    p = self.percepts_at(cell)
                    percept_y = y0 + 15
                    if p["breeze"]:
                        self.canvas.create_text(
                            x0 + 10,
                            percept_y,
                            text="B",
                            anchor="nw",
                            font=("Helvetica", 12, "bold"),
                            fill=COLORS["breeze"],
                        )
                    if p["stench"]:
                        self.canvas.create_text(
                            x1 - 10,
                            percept_y,
                            text="S",
                            anchor="ne",
                            font=("Helvetica", 12, "bold"),
                            fill=COLORS["stench"],
                        )

                # Show dangers only if show_dangers is enabled AND player visited an adjacent cell
                adjacent_visited = any(
                    nbr in self.visited_cells for nbr in adjacent(grid_size, row, col)
                )
                if self.show_dangers and adjacent_visited:
                    if cell in self.world["pits"]:
                        self.canvas.create_oval(
                            cx - 25,
                            cy - 25,
                            cx + 25,
                            cy + 25,
                            fill=COLORS["pit"],
                            outline="#ff0000",
                            width=2,
                        )
                        self.canvas.create_text(
                            cx,
                            cy,
                            text="P",
                            font=("Helvetica", 18, "bold"),
                            fill="#ff6666",
                        )
                    if cell == self.world["wumpus"]:
                        self.canvas.create_oval(
                            cx - 25,
                            cy - 25,
                            cx + 25,
                            cy + 25,
                            fill="#4a0000",
                            outline=COLORS["wumpus"],
                            width=2,
                        )
                        self.canvas.create_text(
                            cx,
                            cy,
                            text="W",
                            font=("Helvetica", 18, "bold"),
                            fill=COLORS["wumpus"],
                        )

                # Draw gold
                if cell == self.world["gold"]:
                    self.canvas.create_oval(
                        cx - 20,
                        cy - 20,
                        cx + 20,
                        cy + 20,
                        fill="#b8860b",
                        outline=COLORS["gold"],
                        width=3,
                    )
                    self.canvas.create_text(
                        cx,
                        cy,
                        text="G",
                        font=("Helvetica", 16, "bold"),
                        fill=COLORS["gold"],
                    )

        # Draw agent on top
        a_row, a_col = self.agent_cell
        ax = a_col * CELL_SIZE + CELL_SIZE // 2
        ay = a_row * CELL_SIZE + CELL_SIZE // 2

        # Agent glow effect
        self.canvas.create_oval(
            ax - 30, ay - 30, ax + 30, ay + 30, fill="#003322", outline=""
        )
        self.canvas.create_oval(
            ax - 22, ay - 22, ax + 22, ay + 22, fill="#004433", outline=""
        )
        self.canvas.create_text(
            ax,
            ay,
            text="A",
            font=("Helvetica", 28, "bold"),
            fill=COLORS["agent"],
        )


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
