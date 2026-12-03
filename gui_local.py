import tkinter as tk

from checkers import Checkers
from podskazka_hod import suggest_move


CELL = 72
LIGHT = "#f2dfc2"
DARK = "#967052"


class CheckersGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Русские шашки — личный просмотр")
        self.game = Checkers()
        self.selected = None
        self.mode = tk.StringVar(value="friend")

        self.status = tk.StringVar()
        tk.Label(root, textvariable=self.status, font=("Arial", 14)).pack(pady=8)

        self.canvas = tk.Canvas(
            root, width=8 * CELL, height=8 * CELL, highlightthickness=0
        )
        self.canvas.pack(padx=10)
        self.canvas.bind("<Button-1>", self.on_click)

        tk.Radiobutton(
            root, text="С другом", variable=self.mode,
            value="friend", command=self.new_game
        ).pack()

        tk.Radiobutton(
            root, text="С алгоритмом", variable=self.mode,
            value="computer", command=self.new_game
        ).pack()        
        tk.Button(root, text="Новая игра", command=self.new_game).pack(pady=8)
        tk.Button(root, text="Подсказка", command=self.show_hint).pack(pady=8)
        self.redraw()

    def new_game(self):
        self.game = Checkers()
        self.selected = None
        self.redraw()

    def redraw(self):
        self.canvas.delete("all")
        legal = self.game.get_legal_moves()
        targets = {
            (move[2], move[3])
            for move in legal
            if self.selected == (move[0], move[1])
        }

        for row in range(8):
            for col in range(8):
                x0, y0 = col * CELL, row * CELL
                x1, y1 = x0 + CELL, y0 + CELL
                color = DARK if (row + col) % 2 else LIGHT
                if (row, col) == self.selected:
                    color = "#f4c95d"
                elif (row, col) in targets:
                    color = "#82b37a"
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=color, outline=color)

                piece = self.game.board[row][col]
                if piece == 0:
                    continue
                fill = "#f9f9f9" if piece > 0 else "#292929"
                outline = "#333333" if piece > 0 else "#eeeeee"
                self.canvas.create_oval(
                    x0 + 8, y0 + 8, x1 - 8, y1 - 8,
                    fill=fill, outline=outline, width=2,
                )
                if abs(piece) == 2:
                    text_color = "#292929" if piece > 0 else "#f9f9f9"
                    self.canvas.create_text(
                        x0 + CELL / 2, y0 + CELL / 2,
                        text="Д", fill=text_color, font=("Arial", 25, "bold"),
                    )

        result = self.game.get_result()
        if result == 0:
            message = "Ничья"
        elif result in (1, -1):
            message = "Победили белые" if result == 1 else "Победили чёрные"
        else:
            player = "белых" if self.game.current_player == 1 else "чёрных"
            message = f"Ход {player}"
            if self.game.continue_from is not None:
                message += " — продолжите взятие"
        self.status.set(message)

    def on_click(self, event):
        row, col = event.y // CELL, event.x // CELL
        if not (0 <= row < 8 and 0 <= col < 8):
            return
        if self.game.get_result() is not None:
            return
        if self.mode.get() == "computer" and self.game.current_player == -1:
            return

        legal = self.game.get_legal_moves()
        if self.selected is not None:
            move = (*self.selected, row, col)
            if move in legal:
                self.game.make_move(*move)
                self.selected = self.game.continue_from
                self.redraw()

                if self.mode.get() == "computer" and self.game.current_player == -1:
                    self.root.after(150, self.computer_turn)
                return

        piece = self.game.board[row][col]
        can_select = piece * self.game.current_player > 0 and any(
            move[:2] == (row, col) for move in legal
        )
        self.selected = (row, col) if can_select else None
        self.redraw()

    def show_hint(self):
        move = suggest_move(self.game, depth=4)
        if move is None:
            return

        self.selected = move[:2]
        self.redraw()
        self.status.set(f"Подсказка: {move[:2]} → {move[2:]}")

    def computer_turn(self):
        if self.mode.get() != "computer":
            return
        if self.game.current_player != -1 or self.game.get_result() is not None:
            return

        while self.game.current_player == -1 and self.game.get_result() is None:
            move = suggest_move(self.game, depth=5)
            if move is None:
                break
            self.game.make_move(*move)

        self.selected = None
        self.redraw()


if __name__ == "__main__":
    root = tk.Tk()
    CheckersGUI(root)
    root.mainloop()
