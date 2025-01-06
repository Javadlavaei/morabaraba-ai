from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from morabaraba.ai import DIFFICULTY_DEPTHS, choose_move
from morabaraba.board import CONNECTIONS, NODES, PLAYER_1, PLAYER_2, MorabarabaBoard

P1_COLOR = "#38bdf8"
P2_COLOR = "#f87171"
BG_COLOR = "#0f172a"
PANEL_COLOR = "#1e293b"
LINE_COLOR = "#64748b"


class MorabarabaApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Morabaraba AI")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)

        self.board = MorabarabaBoard()
        self.mode_var = tk.StringVar(value="ai")
        self.diff_var = tk.StringVar(value="medium")
        self.ai_busy = False

        self._build_sidebar()
        self.canvas = tk.Canvas(
            self.root,
            width=800,
            height=800,
            bg="#111827",
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=1, padx=12, pady=12)
        self.canvas.bind("<Button-1>", self._on_click)
        self._redraw()

    def _build_sidebar(self) -> None:
        panel = tk.Frame(self.root, bg=PANEL_COLOR, padx=16, pady=16, width=220)
        panel.grid(row=0, column=0, sticky="ns", padx=(12, 0), pady=12)

        tk.Label(
            panel,
            text="Morabaraba",
            font=("TkDefaultFont", 16, "bold"),
            fg="#f1f5f9",
            bg=PANEL_COLOR,
        ).pack(anchor="w", pady=(0, 12))

        self.status_label = tk.Label(
            panel,
            text="Player 1 turn",
            font=("TkDefaultFont", 11, "bold"),
            fg=P1_COLOR,
            bg=PANEL_COLOR,
        )
        self.status_label.pack(anchor="w", pady=(0, 12))

        self.score_label = tk.Label(
            panel,
            text="",
            font=("TkDefaultFont", 11),
            fg="#e2e8f0",
            bg=PANEL_COLOR,
            justify="left",
        )
        self.score_label.pack(anchor="w", pady=(0, 16))

        tk.Label(panel, text="Mode", fg="#94a3b8", bg=PANEL_COLOR).pack(anchor="w")
        tk.Radiobutton(
            panel,
            text="vs AI (Alpha-Beta)",
            variable=self.mode_var,
            value="ai",
            fg="#e2e8f0",
            bg=PANEL_COLOR,
            selectcolor="#0f172a",
            command=self.reset_game,
        ).pack(anchor="w")
        tk.Radiobutton(
            panel,
            text="Two Players",
            variable=self.mode_var,
            value="2p",
            fg="#e2e8f0",
            bg=PANEL_COLOR,
            selectcolor="#0f172a",
            command=self.reset_game,
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(panel, text="AI Depth", fg="#94a3b8", bg=PANEL_COLOR).pack(anchor="w")
        for label in ("easy", "medium", "hard"):
            tk.Radiobutton(
                panel,
                text=f"{label.title()} (d={DIFFICULTY_DEPTHS[label]})",
                variable=self.diff_var,
                value=label,
                fg="#e2e8f0",
                bg=PANEL_COLOR,
                selectcolor="#0f172a",
            ).pack(anchor="w")

        self.stats_label = tk.Label(
            panel,
            text="",
            font=("TkDefaultFont", 9),
            fg="#94a3b8",
            bg=PANEL_COLOR,
            justify="left",
        )
        self.stats_label.pack(anchor="w", pady=(16, 16))

        tk.Button(
            panel,
            text="New Game",
            command=self.reset_game,
            bg="#0284c7",
            fg="#ffffff",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            cursor="hand2",
        ).pack(fill=tk.X)

    def reset_game(self) -> None:
        self.ai_busy = False
        self.board = MorabarabaBoard()
        self.stats_label.config(text="")
        self._redraw()

    def _redraw(self) -> None:
        self.canvas.delete("all")
        for a, b in CONNECTIONS:
            x1, y1 = NODES[a]
            x2, y2 = NODES[b]
            self.canvas.create_line(x1, y1, x2, y2, fill=LINE_COLOR, width=2)

        for mill, owner in self.board.completed_mills.items():
            color = P1_COLOR if owner == PLAYER_1 else P2_COLOR
            coords = [NODES[n] for n in mill]
            for i in range(2):
                self.canvas.create_line(
                    coords[i][0], coords[i][1], coords[i + 1][0], coords[i + 1][1],
                    fill=color, width=5,
                )

        for node, (x, y) in NODES.items():
            owner = self.board.state[node]
            if owner == PLAYER_1:
                fill = P1_COLOR
            elif owner == PLAYER_2:
                fill = P2_COLOR
            else:
                fill = "#0f172a"
            self.canvas.create_oval(
                x - 16, y - 16, x + 16, y + 16, fill=fill, outline="#cbd5e1", width=2
            )
            if owner == 0:
                self.canvas.create_text(x, y, text=node, fill="#94a3b8", font=("TkDefaultFont", 8))

        scores = self.board.scores()
        self.score_label.config(
            text=(
                f"P1 (Blue): {scores[PLAYER_1]}  ({self.board.pieces_left(PLAYER_1)} left)\n"
                f"P2 (Red):  {scores[PLAYER_2]}  ({self.board.pieces_left(PLAYER_2)} left)"
            )
        )
        if self.board.is_game_over():
            winner = self.board.winner()
            if winner == PLAYER_1:
                self.status_label.config(text="Player 1 wins!", fg=P1_COLOR)
            elif winner == PLAYER_2:
                self.status_label.config(text="Player 2 wins!", fg=P2_COLOR)
            else:
                self.status_label.config(text="Draw!", fg="#e2e8f0")
        elif self.ai_busy:
            self.status_label.config(text="AI thinking...", fg=P2_COLOR)
        elif self.board.current_player == PLAYER_1:
            self.status_label.config(text="Player 1 turn", fg=P1_COLOR)
        else:
            self.status_label.config(text="Player 2 turn", fg=P2_COLOR)

    def _on_click(self, event) -> None:
        if self.ai_busy or self.board.is_game_over():
            return
        clicked = None
        for node, (x, y) in NODES.items():
            if (event.x - x) ** 2 + (event.y - y) ** 2 <= 20**2:
                clicked = node
                break
        if clicked is None or self.board.state[clicked] != 0:
            return
        self.board.apply_move(clicked)
        self._redraw()
        if self.board.is_game_over():
            self._announce_winner()
            return
        if self.mode_var.get() == "ai" and self.board.current_player == PLAYER_2:
            self.ai_busy = True
            self._redraw()
            self.root.after(120, self._run_ai_turn)

    def _run_ai_turn(self) -> None:
        depth = DIFFICULTY_DEPTHS.get(self.diff_var.get(), 3)
        res = choose_move(self.board, depth=depth, maximizing_player=PLAYER_2)
        if res.move is not None:
            self.board.apply_move(res.move)
            self.stats_label.config(
                text=(
                    f"Last AI move: {res.move}\n"
                    f"Nodes: {res.nodes_evaluated}\n"
                    f"Cutoffs: {res.pruned_branches}"
                )
            )
        self.ai_busy = False
        self._redraw()
        if self.board.is_game_over():
            self._announce_winner()

    def _announce_winner(self) -> None:
        scores = self.board.scores()
        winner = self.board.winner()
        label = (
            "Player 1 (Blue)"
            if winner == PLAYER_1
            else "Player 2 (Red)"
            if winner == PLAYER_2
            else "Draw"
        )
        messagebox.showinfo(
            "Game Over",
            f"Winner: {label}\nP1: {scores[PLAYER_1]} | P2: {scores[PLAYER_2]}",
        )


def main() -> None:
    root = tk.Tk()
    MorabarabaApp(root)
    root.mainloop()
