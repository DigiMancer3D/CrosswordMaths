#!/usr/bin/env python3
import sys
import random
import json
from PyQt6.QtWidgets import (
    QApplication, QWidget, QGridLayout, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPainter

MINT = "#00ff99"

class DigitCell(QLineEdit):
    def __init__(self, row, col, number=""):
        super().__init__()
        self.row = row
        self.col = col
        self.number = number
        self.setMaxLength(1)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFont(QFont("Monospace", 24, QFont.Weight.Bold))
        self.setFixedSize(64, 64)
        self.default_style = "QLineEdit {background:#222; color:white; border:3px solid #555; border-radius:8px;}"
        self.setStyleSheet(self.default_style)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.number:
            p = QPainter(self)
            p.setFont(QFont("Sans", 10, QFont.Weight.Bold))
            p.setPen(Qt.GlobalColor.white)
            p.drawText(5, 15, self.number)


class MathCrosswordFinal(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Math Crossword – Weaving & Connected")
        self.resize(1000, 1050)
        self.setStyleSheet("background:#111;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20,20,20,20)
        layout.setSpacing(20)

        title = QLabel("MATH CROSSWORD – Weaving Puzzle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Sans", 34, QFont.Weight.Bold))
        title.setStyleSheet(f"color:{MINT};")
        layout.addWidget(title)

        self.stats_label = QLabel("")
        self.stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.stats_label.setFont(QFont("Sans", 18))
        self.stats_label.setStyleSheet("color:#ddd;")
        layout.addWidget(self.stats_label)

        self.grid_frame = QFrame()
        self.grid_frame.setStyleSheet("background:#000; padding:20px; border-radius:15px;")
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(6)
        self.grid_frame.setLayout(self.grid_layout)
        layout.addWidget(self.grid_frame, alignment=Qt.AlignmentFlag.AlignCenter)

        self.clue_label = QLabel("Generating puzzle...")
        self.clue_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.clue_label.setMinimumHeight(110)
        self.clue_label.setFont(QFont("Sans", 22))
        self.clue_label.setStyleSheet("color:#ddd; background:#222; padding:25px; border-radius:12px;")
        layout.addWidget(self.clue_label)

        btns = QHBoxLayout()
        new_btn = QPushButton("New Puzzle")
        reveal_btn = QPushButton("Show Solution")
        for b, col in zip((new_btn, reveal_btn), (MINT, "#ff6b6b")):
            b.setFont(QFont("Sans", 18, QFont.Weight.Bold))
            b.setFixedHeight(70)
            b.setStyleSheet(f"background:{col}; color:black; border-radius:12px;")
            btns.addWidget(b)
        layout.addLayout(btns)

        new_btn.clicked.connect(self.new_puzzle)
        reveal_btn.clicked.connect(self.reveal_solution)

        self.cells = {}
        self.words = []
        self.solution = {}
        self.current_cells = []
        self.used_solve = False
        self.is_completed = False

        self.load_stats()
        self.difficulty = max(1, self.stats["completed"] // 20 + 1)
        self.update_stats_label()

        # Generate first puzzle
        self.new_puzzle()

    def load_stats(self):
        try:
            with open("stats.json", "r") as f:
                self.stats = json.load(f)
        except:
            self.stats = {"completed": 0, "streak": 0, "longest_streak": 0}

    def save_stats(self):
        with open("stats.json", "w") as f:
            json.dump(self.stats, f)

    def update_stats_label(self):
        self.stats_label.setText(
            f"Completed: {self.stats['completed']} | Streak: {self.stats['streak']} | "
            f"Longest: {self.stats['longest_streak']} | Level: {self.difficulty}"
        )

    def new_puzzle(self):
        if not self.is_completed and self.stats["streak"] > 0:
            self.stats["streak"] = 0
            self.save_stats()
            self.update_stats_label()

        self.used_solve = False
        self.is_completed = False
        self.difficulty = max(1, self.stats["completed"] // 20 + 1)
        self.generate_weaving_puzzle()
        self.clue_label.setText("Click any numbered square to begin")

    def is_connected(self, all_white, grid):
        if not all_white:
            return True
        visited = set()
        start = next(iter(all_white))
        stack = [start]
        directions = [(-1,0), (1,0), (0,-1), (0,1)]

        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            r, c = current
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and (nr, nc) in all_white and (nr, nc) not in visited:
                    stack.append((nr, nc))

        return len(visited) == len(all_white)

    def generate_weaving_puzzle(self):
        size = 6
        max_gen_attempts = 50
        for _ in range(max_gen_attempts):
            # Adjust num_black based on difficulty (more blacks = shorter words = easier)
            min_black = 12 - (self.difficulty - 1) * 2
            max_black = 20 - (self.difficulty - 1) * 2
            num_black = random.randint(max(8, min_black), min(24, max_black))
            possible_pos = [(r,c) for r in range(size) for c in range(size)]
            blacks = set(random.sample(possible_pos, num_black))

            # Fill digits, allow 0 except leading
            grid = [[None]*size for _ in range(size)]
            for r in range(size):
                for c in range(size):
                    if (r,c) not in blacks:
                        grid[r][c] = str(random.randint(0,9))  # Allow 0

            # Extract words and eliminate isolated
            valid = False
            inner_attempts = 0
            max_inner = 50  # Limit to prevent hang
            while not valid and inner_attempts < max_inner:
                inner_attempts += 1
                across = []
                for r in range(size):
                    c = 0
                    while c < size:
                        if grid[r][c] is None:
                            c += 1
                            continue
                        start = c
                        while c < size and grid[r][c] is not None:
                            c += 1
                        length = c - start
                        if length >= 2:
                            cells = [(r, start+i) for i in range(length)]
                            answer = ''.join(grid[r][start+i] for i in range(length))
                            # Fix leading 0
                            if answer[0] == '0' and length > 1:
                                grid[r][start] = str(random.randint(1,9))
                                continue  # Retry this line next iteration
                            try:
                                n = int(answer)
                            except ValueError:
                                continue
                            expr = self.make_simple_expr(n)
                            across.append({"dir":"Across", "cells":cells, "expr":expr, "answer":answer})
                        elif length == 1:
                            pos = (r, start)
                            grid[r][start] = None
                            blacks.add(pos)

                down = []
                for c in range(size):
                    r = 0
                    while r < size:
                        if grid[r][c] is None:
                            r += 1
                            continue
                        start = r
                        while r < size and grid[r][c] is not None:
                            r += 1
                        length = r - start
                        if length >= 2:
                            cells = [(start+i, c) for i in range(length)]
                            answer = ''.join(grid[start+i][c] for i in range(length))
                            # Fix leading 0
                            if answer[0] == '0' and length > 1:
                                grid[start][c] = str(random.randint(1,9))
                                continue
                            try:
                                n = int(answer)
                            except ValueError:
                                continue
                            expr = self.make_hard_expr(n)
                            down.append({"dir":"Down", "cells":cells, "expr":expr, "answer":answer})
                        elif length == 1:
                            pos = (start, c)
                            grid[start][c] = None
                            blacks.add(pos)

                words = across + down

                covered = set()
                for w in words:
                    covered.update(w["cells"])

                all_white = set((r,c) for r in range(size) for c in range(size) if grid[r][c] is not None)

                connected = self.is_connected(all_white, grid)

                if covered == all_white and len(words) >= 8 and connected:
                    valid = True
                if not all_white:
                    break

            if valid:
                self.words = words
                break

        if not valid:
            self.load_fallback_puzzle()
            return

        # Sort and number
        self.words.sort(key=lambda w: (w['dir']=='Down', len(w['answer'])))
        for i, w in enumerate(self.words, 1):
            w['num'] = str(i)

        # Solution
        self.solution = {}
        for r in range(size):
            for c in range(size):
                if grid[r][c] is not None:
                    self.solution[(r,c)] = grid[r][c]

        # Build grid
        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.itemAt(i).widget().setParent(None)
        self.cells.clear()

        num_starts = {w["cells"][0]: w['num'] for w in self.words}

        for r in range(size):
            for c in range(size):
                if grid[r][c] is None:
                    bw = QLabel()
                    bw.setFixedSize(64,64)
                    bw.setStyleSheet("background:#000;")
                    self.grid_layout.addWidget(bw, r, c)
                else:
                    num = num_starts.get((r,c), "")
                    cell = DigitCell(r, c, num)
                    cell.textChanged.connect(self.on_text_changed)
                    cell.mousePressEvent = lambda e, cell=cell: self.select_word(cell)
                    cell.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
                    self.cells[(r,c)] = cell
                    self.grid_layout.addWidget(cell, r, c)

        self.current_cells = []
        self.highlight_word()

    def load_fallback_puzzle(self):
        # Use a known good configuration
        size = 6
        blacks = [(0,3),(0,4),(0,5),(1,5),(2,5),(3,2),(3,3),(3,4),(4,0),(4,1),(5,0),(5,1),(5,2)]
        grid = [
            ['2', '3', '4', None, None, None],
            ['5', '6', '7', '8', '9', None],
            ['1', '0', '1', '2', '3', None],
            ['4', '5', None, None, None, '6'],
            [None, None, '7', '8', '9', '0'],
            [None, None, None, '1', '2', '3']
        ]

        # Extract across and down
        across = []
        for r in range(size):
            c = 0
            while c < size:
                if grid[r][c] is None:
                    c += 1
                    continue
                start = c
                while c < size and grid[r][c] is not None:
                    c += 1
                length = c - start
                if length >= 2:
                    cells = [(r, start+i) for i in range(length)]
                    answer = ''.join(grid[r][start+i] for i in range(length))
                    expr = self.make_simple_expr(int(answer))
                    across.append({"dir":"Across", "cells":cells, "expr":expr, "answer":answer})

        down = []
        for c in range(size):
            r = 0
            while r < size:
                if grid[r][c] is None:
                    r += 1
                    continue
                start = r
                while r < size and grid[r][c] is not None:
                    r += 1
                length = r - start
                if length >= 2:
                    cells = [(start+i, c) for i in range(length)]
                    answer = ''.join(grid[start+i][c] for i in range(length))
                    expr = self.make_hard_expr(int(answer))
                    down.append({"dir":"Down", "cells":cells, "expr":expr, "answer":answer})

        self.words = across + down
        self.words.sort(key=lambda w: (w['dir']=='Down', len(w['answer'])))
        for i, w in enumerate(self.words, 1):
            w['num'] = str(i)

        self.solution = {}
        for r in range(size):
            for c in range(size):
                if grid[r][c] is not None:
                    self.solution[(r,c)] = grid[r][c]

        for i in reversed(range(self.grid_layout.count())):
            self.grid_layout.itemAt(i).widget().setParent(None)
        self.cells.clear()

        num_starts = {w["cells"][0]: w['num'] for w in self.words}

        for r in range(size):
            for c in range(size):
                if grid[r][c] is None:
                    bw = QLabel()
                    bw.setFixedSize(64,64)
                    bw.setStyleSheet("background:#000;")
                    self.grid_layout.addWidget(bw, r, c)
                else:
                    num = num_starts.get((r,c), "")
                    cell = DigitCell(r, c, num)
                    cell.textChanged.connect(self.on_text_changed)
                    cell.mousePressEvent = lambda e, cell=cell: self.select_word(cell)
                    cell.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
                    self.cells[(r,c)] = cell
                    self.grid_layout.addWidget(cell, r, c)

        self.current_cells = []
        self.highlight_word()

    def make_simple_expr(self, n):
        a = random.randint(1, n-1)
        b = n - a
        return f"{a} + {b} ="

    def make_hard_expr(self, n):
        factors = [i for i in range(2, int(n**0.5)+1) if n % i == 0]
        if factors:
            f = random.choice(factors)
            return f"{n//f} × {f} ="
        else:
            mul = random.randint(2, 20)
            return f"{n * mul} ÷ {mul} ="

    def select_word(self, clicked_cell):
        r, c = clicked_cell.row, clicked_cell.col
        for word in self.words:
            if word["cells"][0] == (r, c):
                self.current_cells = [self.cells[pos] for pos in word["cells"]]
                self.highlight_word()
                qmarks = " ?" * len(word["answer"])
                self.clue_label.setText(
                    f"<b style='color:{MINT}; font-size:26pt;'>{word['num']} {word['dir'].upper()}</b><br>"
                    f"<span style='font-size:24pt; color:#ccffcc;'>{word['expr']}</span>{qmarks}"
                )
                self.current_cells[0].setFocus()
                self.current_cells[0].selectAll()
                return

    def highlight_word(self):
        for cell in self.cells.values():
            cell.setStyleSheet(cell.default_style)
        for cell in self.current_cells:
            cell.setStyleSheet(cell.default_style.replace("#555", MINT) +
                               f"border:4px solid {MINT};")

    def on_text_changed(self):
        sender = self.sender()
        if self.current_cells:
            try:
                idx = self.current_cells.index(sender)
                if idx < len(self.current_cells)-1:
                    self.current_cells[idx+1].setFocus()
                    self.current_cells[idx+1].selectAll()
            except ValueError:
                pass
        self.update_colors()
        self.check_completion()

    def update_colors(self):
        for pos, cell in self.cells.items():
            entered = cell.text()
            correct = self.solution[pos]
            if entered == correct:
                cell.setStyleSheet(cell.default_style.replace("#222", "#003300"))
            elif entered:
                cell.setStyleSheet(cell.default_style.replace("#222", "#330000"))
            else:
                cell.setStyleSheet(cell.default_style)

    def check_completion(self):
        if all(self.cells[pos].text() == self.solution[pos] for pos in self.cells):
            self.clue_label.setText(f"<b style='color:{MINT}; font-size:36pt;'>PUZZLE COMPLETE!</b>")
            if not self.used_solve:
                self.stats["completed"] += 1
                self.stats["streak"] += 1
                self.stats["longest_streak"] = max(self.stats["longest_streak"], self.stats["streak"])
                self.save_stats()
                self.update_stats_label()
            self.is_completed = True

    def reveal_solution(self):
        self.used_solve = True
        for pos, digit in self.solution.items():
            self.cells[pos].setText(digit)
        self.update_colors()
        self.check_completion()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MathCrosswordFinal()
    window.show()
    sys.exit(app.exec())
