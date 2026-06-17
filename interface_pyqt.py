"""
Sudoku 4x4 Solver - Interface Professionnelle Dark Mode
Utilise les fonctions du module sudoku_solver.py
"""

import sys
import random
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QGridLayout, QVBoxLayout,
    QHBoxLayout, QLabel, QPushButton, QFrame, QMessageBox,
    QComboBox, QProgressBar, QLineEdit, QTextEdit
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIntValidator

from sudoku_solver import solve_sudoku, SudokuCSP

# ============================================================
# STYLES QSS - DARK MODE
# ============================================================

QSS_STYLE = """
QMainWindow { background-color: #121218; }
QFrame#card {
    background-color: #1e1e28;
    border-radius: 12px;
    border: 1px solid #323241;
}
QFrame#grid_container {
    background-color: #161620;
    border-radius: 16px;
    border: 1px solid #323241;
}
QLabel {
    color: #e6e6f0;
    font-family: 'Segoe UI', sans-serif;
}
QLabel#title {
    color: #64b4ff;
    font-size: 24px;
    font-weight: bold;
}
QLabel#subtitle {
    color: #a0a0b4;
    font-size: 13px;
}
QLabel#step_info_label {
    color: #64b4ff;
    font-size: 12px;
    font-weight: bold;
    text-transform: uppercase;
}
QLabel#step_message {
    color: #c0c0d0;
    font-size: 14px;
    font-weight: 500;
}
QLabel#step_detail {
    color: #8888a0;
    font-size: 13px;
}
QPushButton {
    background-color: #2a2a3a;
    border: none;
    border-radius: 10px;
    color: #e6e6f0;
    font-family: 'Segoe UI', sans-serif;
    font-size: 14px;
    font-weight: 600;
    padding: 10px 20px;
}
QPushButton:hover { background-color: #3a3a50; }
QPushButton#primary {
    background-color: #3278dd;
    color: white;
}
QPushButton#primary:hover { background-color: #4a8aff; }
QPushButton#warning {
    background-color: #c4903a;
    color: white;
}
QPushButton#warning:hover { background-color: #dbaa4a; }
QPushButton#secondary {
    background-color: #2a2a3a;
    color: #a0a0b4;
}
QPushButton#secondary:hover {
    background-color: #3a3a50;
    color: #e6e6f0;
}
QPushButton:disabled {
    background-color: #1a1a24;
    color: #555565;
}
QComboBox {
    background-color: #1e1e28;
    border: 2px solid #323241;
    border-radius: 10px;
    color: #e6e6f0;
    font-family: 'Segoe UI', sans-serif;
    font-size: 13px;
    padding: 8px 16px;
}
QComboBox:hover { border: 2px solid #4a5a7a; }
QComboBox QAbstractItemView {
    background-color: #1e1e28;
    border: 2px solid #323241;
    border-radius: 10px;
    color: #e6e6f0;
    selection-background-color: #2a3a5a;
}
QProgressBar {
    background-color: #1a1a24;
    border: none;
    border-radius: 6px;
    height: 8px;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #3278dd, stop:1 #50c878);
    border-radius: 6px;
}
QTextEdit {
    background-color: #12121c;
    border: 1px solid #2a2a38;
    border-radius: 8px;
    color: #b0b0c8;
    font-family: 'Consolas', monospace;
    font-size: 12px;
    padding: 8px;
}
"""

# ============================================================
# CELLULE DE GRILLE
# ============================================================

class SudokuCell(QFrame):
    value_changed = pyqtSignal(int, int, int)
    
    def __init__(self, row, col, parent=None):
        super().__init__(parent)
        self.row = row
        self.col = col
        self._value = 0
        self._is_fixed = False
        
        self.setFixedSize(85, 85)
        self.setStyleSheet("""
            QFrame {
                background-color: #1e1e28;
                border-radius: 8px;
                border: 2px solid #2a2a3a;
            }
            QFrame:hover { border: 2px solid #3a4a6a; }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(4, 4, 4, 4)
        
        self.value_label = QLabel("")
        self.value_label.setAlignment(Qt.AlignCenter)
        self.value_label.setFont(QFont("Segoe UI", 22, QFont.Bold))
        self.value_label.setStyleSheet("color: #e6e6f0;")
        layout.addWidget(self.value_label, 1)
        
        self.domain_label = QLabel("")
        self.domain_label.setAlignment(Qt.AlignCenter)
        self.domain_label.setFont(QFont("Segoe UI", 8))
        self.domain_label.setStyleSheet("color: #60607a;")
        layout.addWidget(self.domain_label, 0)
        
        self.setLayout(layout)
        self.mouseDoubleClickEvent = self._on_double_click
        self.editor = None
    
    def _on_double_click(self, event):
        if self._is_fixed:
            return
        
        self.editor = QLineEdit(self)
        self.editor.setGeometry(10, 10, 65, 65)
        self.editor.setAlignment(Qt.AlignCenter)
        self.editor.setFont(QFont("Segoe UI", 22, QFont.Bold))
        self.editor.setMaxLength(1)
        self.editor.setValidator(QIntValidator(1, 4))
        self.editor.setStyleSheet("""
            QLineEdit {
                background-color: #1a1a2a;
                border: 2px solid #4a8aff;
                border-radius: 8px;
                color: #64b4ff;
            }
        """)
        self.editor.setText(str(self._value) if self._value != 0 else "")
        self.editor.selectAll()
        self.editor.show()
        self.editor.setFocus()
        self.editor.returnPressed.connect(self._finish_edit)
        self.editor.editingFinished.connect(self._finish_edit)
    
    def _finish_edit(self):
        if self.editor:
            text = self.editor.text()
            if text and text.isdigit():
                val = int(text)
                if 1 <= val <= 4:
                    self.set_value(val)
            self.editor.deleteLater()
            self.editor = None
    
    def set_value(self, val, fixed=False, assigned=False):
        self._value = val
        self._is_fixed = fixed
        
        if val == 0:
            self.value_label.setText("")
        else:
            self.value_label.setText(str(val))
            if fixed:
                self.value_label.setStyleSheet("color: #64b4ff;")
            elif assigned:
                self.value_label.setStyleSheet("color: #50c878;")
            else:
                self.value_label.setStyleSheet("color: #e6e6f0;")
        
        self.value_changed.emit(self.row, self.col, val)
    
    def set_domain(self, domain):
        if domain and len(domain) > 1:
            self.domain_label.setText(" ".join(map(str, domain)))
        else:
            self.domain_label.setText("")
    
    def set_highlight(self, highlight=True):
        if highlight:
            self.setStyleSheet("""
                QFrame {
                    background-color: #2a3a5a;
                    border-radius: 8px;
                    border: 2px solid #4a8aff;
                }
            """)
        else:
            self.setStyleSheet("""
                QFrame {
                    background-color: #1e1e28;
                    border-radius: 8px;
                    border: 2px solid #2a2a3a;
                }
            """)
    
    def animate_value(self, val):
        self.value_label.setText(str(val))
        self.value_label.setStyleSheet("color: #4a8aff; font-size: 26px;")
        QTimer.singleShot(400, lambda: self._reset_animation())
    
    def _reset_animation(self):
        if self._value != 0:
            if self._is_fixed:
                self.value_label.setStyleSheet("color: #64b4ff;")
            else:
                self.value_label.setStyleSheet("color: #50c878;")


# ============================================================
# GRILLE PRINCIPALE
# ============================================================

class SudokuGrid(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.cells = {}
        self.puzzle = [[0]*4 for _ in range(4)]
        self._build_grid()
    
    def _build_grid(self):
        layout = QGridLayout()
        layout.setSpacing(4)
        layout.setContentsMargins(8, 8, 8, 8)
        
        for r in range(4):
            for c in range(4):
                cell = SudokuCell(r, c, self)
                cell.value_changed.connect(self._on_cell_changed)
                layout.addWidget(cell, r, c)
                self.cells[(r, c)] = cell
        
        self.setLayout(layout)
    
    def _on_cell_changed(self, r, c, val):
        self.puzzle[r][c] = val
    
    def set_puzzle(self, grid):
        self.puzzle = [row[:] for row in grid]
        for r in range(4):
            for c in range(4):
                val = grid[r][c] if grid[r][c] != 0 else 0
                self.cells[(r, c)].set_value(val, fixed=(val != 0))
                self.cells[(r, c)].set_domain([])
    
    def update_from_csp(self, csp, animated_cells=None):
        """Met à jour la grille à partir d'un objet SudokuCSP."""
        grid = csp.get_grid()
        domains = csp.domains
        
        for r in range(4):
            for c in range(4):
                cell = self.cells[(r, c)]
                val = grid[r][c] if grid[r][c] != 0 else 0
                
                # Ne pas écraser les valeurs fixes
                if self.puzzle[r][c] != 0:
                    continue
                
                if val != 0:
                    cell.set_value(val, assigned=True)
                    if animated_cells and (r, c) in animated_cells:
                        cell.animate_value(val)
                        cell.set_highlight(True)
                else:
                    cell.set_highlight(animated_cells and (r, c) in animated_cells)
                
                var = f"R{r+1}C{c+1}"
                if var in domains:
                    cell.set_domain(domains[var])
    
    def clear_highlights(self):
        for r in range(4):
            for c in range(4):
                self.cells[(r, c)].set_highlight(False)
    
    def get_puzzle(self):
        return [row[:] for row in self.puzzle]
    
    def clear(self):
        for r in range(4):
            for c in range(4):
                self.cells[(r, c)].set_value(0)
                self.cells[(r, c)].set_domain([])
                self.cells[(r, c)].set_highlight(False)
                self.puzzle[r][c] = 0


# ============================================================
# THREAD DE RÉSOLUTION
# ============================================================

class SolverThread(QThread):
    step_updated = pyqtSignal(dict, int, int)
    finished = pyqtSignal(bool, list)
    
    def __init__(self, puzzle, delay=400):
        super().__init__()
        self.puzzle = puzzle
        self.delay = delay
        self.running = True
    
    def run(self):
        # Utiliser solve_sudoku du module
        solution, steps, success = solve_sudoku(
            self.puzzle,
            use_ac3=True,
            use_mrv=True,
            use_lcv=True,
            use_fc=True,
            use_degree=True
        )
        
        # Émettre les étapes une par une avec délai
        for i, step in enumerate(steps):
            if not self.running:
                break
            self.step_updated.emit(step, i + 1, len(steps))
            self.msleep(self.delay)
        
        self.finished.emit(success, steps)
    
    def stop(self):
        self.running = False


# ============================================================
# FENÊTRE PRINCIPALE
# ============================================================

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_step = 0
        self.steps = []
        self.solver_thread = None
        self.is_solving = False
        
        self._init_ui()
        self._setup_default_puzzle()
    
    def _init_ui(self):
        self.setWindowTitle("Sudoku Solver - CP")
        self.setMinimumSize(1100, 750)
        self.setStyleSheet(QSS_STYLE)
        
        central = QWidget()
        central.setStyleSheet("background-color: #121218;")
        self.setCentralWidget(central)
        
        main_layout = QHBoxLayout(central)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(25, 25, 25, 25)
        
        # ===== PANEL GAUCHE =====
        left_panel = QWidget()
        left_panel.setFixedWidth(480)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setSpacing(16)
        
        # Titre
        title_widget = QWidget()
        title_layout = QHBoxLayout(title_widget)
        title_layout.setContentsMargins(0, 0, 0, 0)
        
        title = QLabel("🧩 Sudoku Solver")
        title.setObjectName("title")
        title_layout.addWidget(title)
        
        subtitle = QLabel("Constraint Programming • 4×4")
        subtitle.setObjectName("subtitle")
        title_layout.addWidget(subtitle)
        title_layout.addStretch()
        
        left_layout.addWidget(title_widget)
        
        # Grille
        grid_container = QFrame()
        grid_container.setObjectName("grid_container")
        grid_layout = QVBoxLayout(grid_container)
        grid_layout.setAlignment(Qt.AlignCenter)
        grid_layout.setContentsMargins(10, 10, 10, 10)
        
        self.grid = SudokuGrid(self)
        grid_layout.addWidget(self.grid)
        
        left_layout.addWidget(grid_container)
        
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        left_layout.addWidget(self.progress)
        
        # Navigation
        nav_widget = QWidget()
        nav_layout = QHBoxLayout(nav_widget)
        nav_layout.setSpacing(12)
        
        self.btn_prev = QPushButton("◀ ◀")
        self.btn_prev.setObjectName("secondary")
        self.btn_prev.clicked.connect(self._prev_step)
        self.btn_prev.setEnabled(False)
        self.btn_prev.setFixedWidth(60)
        
        self.step_label = QLabel("Étape 0 / 0")
        self.step_label.setObjectName("subtitle")
        self.step_label.setAlignment(Qt.AlignCenter)
        self.step_label.setFixedWidth(120)
        
        self.btn_next = QPushButton("▶ ▶")
        self.btn_next.setObjectName("secondary")
        self.btn_next.clicked.connect(self._next_step)
        self.btn_next.setEnabled(False)
        self.btn_next.setFixedWidth(60)
        
        nav_layout.addWidget(self.btn_prev)
        nav_layout.addStretch()
        nav_layout.addWidget(self.step_label)
        nav_layout.addStretch()
        nav_layout.addWidget(self.btn_next)
        
        left_layout.addWidget(nav_widget)
        
        # Actions
        action_widget = QWidget()
        action_layout = QHBoxLayout(action_widget)
        action_layout.setSpacing(12)
        
        self.btn_reset = QPushButton("⟲ Réinitialiser")
        self.btn_reset.setObjectName("warning")
        self.btn_reset.clicked.connect(self._reset)
        
        self.btn_clear = QPushButton("🗑️ Effacer")
        self.btn_clear.setObjectName("secondary")
        self.btn_clear.clicked.connect(self._clear_grid)
        
        self.btn_random = QPushButton("🎲 Aléatoire")
        self.btn_random.setObjectName("secondary")
        self.btn_random.clicked.connect(self._random_puzzle)
        
        self.speed_combo = QComboBox()
        self.speed_combo.addItems(["🐢 Lent", "🐇 Moyen", "⚡ Rapide", "💥 Instantané"])
        self.speed_combo.setCurrentIndex(1)
        self.speed_combo.setFixedWidth(120)
        
        action_layout.addWidget(self.btn_reset)
        action_layout.addWidget(self.btn_clear)
        action_layout.addWidget(self.btn_random)
        action_layout.addWidget(self.speed_combo)
        
        left_layout.addWidget(action_widget)
        
        # Bouton Solve
        self.btn_solve = QPushButton("▶ Résoudre")
        self.btn_solve.setObjectName("primary")
        self.btn_solve.clicked.connect(self._solve)
        self.btn_solve.setFixedHeight(50)
        self.btn_solve.setFont(QFont("Segoe UI", 14, QFont.Bold))
        left_layout.addWidget(self.btn_solve)
        
        left_layout.addStretch()
        main_layout.addWidget(left_panel)
        
        # ===== PANEL DROIT =====
        right_panel = QWidget()
        right_panel.setMinimumWidth(350)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setSpacing(16)
        
        # Étape en cours
        step_card = QFrame()
        step_card.setObjectName("card")
        step_card.setFixedHeight(200)
        step_layout = QVBoxLayout(step_card)
        step_layout.setSpacing(8)
        step_layout.setContentsMargins(20, 20, 20, 20)
        
        step_layout.addWidget(QLabel("📌 ÉTAPE EN COURS"))
        step_layout.itemAt(0).widget().setObjectName("step_info_label")
        
        self.step_icon = QLabel("🧩")
        self.step_icon.setFont(QFont("Segoe UI", 32))
        step_layout.addWidget(self.step_icon)
        
        self.step_message = QLabel("Prêt à résoudre")
        self.step_message.setObjectName("step_message")
        self.step_message.setWordWrap(True)
        step_layout.addWidget(self.step_message)
        
        self.step_detail = QLabel("")
        self.step_detail.setObjectName("step_detail")
        self.step_detail.setWordWrap(True)
        step_layout.addWidget(self.step_detail)
        
        right_layout.addWidget(step_card)
        
        # Historique
        history_card = QFrame()
        history_card.setObjectName("card")
        history_layout = QVBoxLayout(history_card)
        history_layout.setContentsMargins(20, 20, 20, 20)
        
        history_header = QHBoxLayout()
        history_header.addWidget(QLabel("📜 HISTORIQUE"))
        history_header.itemAt(0).widget().setObjectName("step_info_label")
        
        self.step_count_label = QLabel("0 étapes")
        self.step_count_label.setObjectName("subtitle")
        history_header.addWidget(self.step_count_label)
        history_header.addStretch()
        history_layout.addLayout(history_header)
        
        self.history_text = QTextEdit()
        self.history_text.setReadOnly(True)
        self.history_text.setFont(QFont("Consolas", 10))
        self.history_text.setStyleSheet("""
            QTextEdit {
                background-color: #12121c;
                border: 1px solid #2a2a38;
                border-radius: 8px;
                color: #b0b0c8;
                padding: 8px;
            }
        """)
        history_layout.addWidget(self.history_text)
        
        right_layout.addWidget(history_card)
        
        # État de la résolution
        status_card = QFrame()
        status_card.setObjectName("card")
        status_card.setFixedHeight(80)
        status_layout = QHBoxLayout(status_card)
        status_layout.setContentsMargins(20, 15, 20, 15)
        
        self.status_dot = QLabel("●")
        self.status_dot.setStyleSheet("color: #4a4a5a; font-size: 20px;")
        status_layout.addWidget(self.status_dot)
        
        self.status_text = QLabel("En attente")
        self.status_text.setObjectName("subtitle")
        status_layout.addWidget(self.status_text)
        status_layout.addStretch()
        
        right_layout.addWidget(status_card)
        
        main_layout.addWidget(right_panel)
    
    def _setup_default_puzzle(self):
        default = [
            [1, 0, 0, 4],
            [0, 0, 0, 0],
            [0, 0, 0, 0],
            [0, 0, 0, 0]
        ]
        self.grid.set_puzzle(default)
        self._reset()
    
    def _get_delay(self):
        speeds = {"🐢 Lent": 800, "🐇 Moyen": 400, "⚡ Rapide": 150, "💥 Instantané": 0}
        return speeds.get(self.speed_combo.currentText(), 400)
    
    def _random_puzzle(self):
        if self.solver_thread and self.solver_thread.isRunning():
            self.solver_thread.stop()
            self.solver_thread.wait()
        
        base = [
            [1, 2, 3, 4],
            [3, 4, 1, 2],
            [2, 1, 4, 3],
            [4, 3, 2, 1]
        ]
        
        nums = list(range(1, 5))
        random.shuffle(nums)
        mapping = {i+1: nums[i] for i in range(4)}
        
        grid = [[mapping[base[r][c]] for c in range(4)] for r in range(4)]
        
        remove_count = random.randint(4, 8)
        positions = [(r, c) for r in range(4) for c in range(4)]
        random.shuffle(positions)
        
        for r, c in positions[:remove_count]:
            grid[r][c] = 0
        
        self.grid.set_puzzle(grid)
        self._reset()
    
    def _clear_grid(self):
        if self.solver_thread and self.solver_thread.isRunning():
            self.solver_thread.stop()
            self.solver_thread.wait()
        
        self.grid.clear()
        self._reset()
    
    def _update_grid(self):
        if not self.steps or self.current_step >= len(self.steps):
            return
        
        step = self.steps[self.current_step]
        
        # Créer un CSP temporaire pour avoir les domaines
        csp = SudokuCSP(self.grid.get_puzzle())
        # Restaurer les domaines depuis l'étape
        csp.domains = step["domains"].copy()
        
        animated = {}
        if self.current_step > 0:
            prev_grid = self.steps[self.current_step - 1]["grid"]
            for r in range(4):
                for c in range(4):
                    if step["grid"][r][c] != prev_grid[r][c] and step["grid"][r][c] != 0:
                        animated[(r, c)] = True
        
        self.grid.update_from_csp(csp, animated)
        
        self.step_label.setText(f"Étape {self.current_step + 1} / {len(self.steps)}")
        self.step_count_label.setText(f"{len(self.steps)} étapes")
        
        # Message humain
        step_type = step["type"]
        msg = self._get_human_message(step_type, step)
        self.step_message.setText(msg)
        
        detail = ""
        if step.get("var"):
            var = step["var"]
            if "C" in var:
                row = var.split("C")[0][1]
                col = var.split("C")[1]
                detail = f"📍 Ligne {row}, Colonne {col}"
        if step.get("removed"):
            detail += f" | 🗑️ Valeurs supprimées: {step['removed']}"
        self.step_detail.setText(detail)
        
        icons = {
            "initial": "🧩",
            "heuristic": "🤔",
            "backtrack": "💡",
            "fc": "🔍",
            "filter": "✂️",
            "ac3": "🔄",
            "solution": "🎉",
            "error": "❌"
        }
        self.step_icon.setText(icons.get(step_type, "📌"))
        
        # Historique
        history = ""
        start = max(0, self.current_step - 20)
        for i in range(start, len(self.steps)):
            s = self.steps[i]
            marker = "▶" if i == self.current_step else " "
            msg = s["message"][:35]
            history += f"{marker} {i+1:2}. {msg}\n"
        self.history_text.setText(history)
        
        self.btn_prev.setEnabled(self.current_step > 0 and not self.is_solving)
        self.btn_next.setEnabled(self.current_step < len(self.steps) - 1 and not self.is_solving)
        
        if step_type == "solution":
            self.status_dot.setStyleSheet("color: #50c878; font-size: 20px;")
            self.status_text.setText("✅ Résolu !")
        elif step_type == "error":
            self.status_dot.setStyleSheet("color: #dc5050; font-size: 20px;")
            self.status_text.setText("❌ Échec")
        else:
            self.status_dot.setStyleSheet("color: #4a8aff; font-size: 20px;")
            self.status_text.setText("⏳ Résolution en cours...")
    
    def _get_human_message(self, step_type, step_data):
        messages = {
            "initial": "🧩 Prêt à résoudre ! Cliquez sur Résoudre.",
            "heuristic": "🤔 Je réfléchis à la prochaine case à remplir...",
            "backtrack": "💡 J'essaie une valeur pour voir si elle fonctionne...",
            "fc": "🔍 Je vérifie les contraintes et élimine les valeurs impossibles.",
            "filter": "✂️ Je réduis les possibilités pour simplifier.",
            "ac3": "🔄 Je propage les contraintes pour tout clarifier.",
            "solution": "🎉 Bravo ! Le Sudoku est résolu !",
            "error": "❌ Cette grille n'a pas de solution."
        }
        
        base = messages.get(step_type, "📌 Traitement en cours...")
        
        var = step_data.get("var")
        if step_type == "backtrack" and var and "C" in var:
            row = var.split("C")[0][1]
            col = var.split("C")[1]
            return f"💡 J'essaie de placer une valeur en ligne {row}, colonne {col}..."
        elif step_type == "heuristic" and var and "C" in var:
            row = var.split("C")[0][1]
            col = var.split("C")[1]
            return f"🤔 Je choisis la case (ligne {row}, colonne {col}) car elle a le moins de possibilités..."
        
        return base
    
    def _next_step(self):
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            self._update_grid()
    
    def _prev_step(self):
        if self.current_step > 0:
            self.current_step -= 1
            self._update_grid()
    
    def _reset(self):
        if self.solver_thread and self.solver_thread.isRunning():
            self.solver_thread.stop()
            self.solver_thread.wait()
        
        self.is_solving = False
        self.current_step = 0
        puzzle = self.grid.get_puzzle()
        csp = SudokuCSP(puzzle)
        csp.record_step("initial", "🧩 Prêt à résoudre")
        self.steps = csp.steps
        self.btn_solve.setEnabled(True)
        self.btn_solve.setText("▶ Résoudre")
        self.btn_solve.setObjectName("primary")
        self.progress.setVisible(False)
        self.grid.clear_highlights()
        self._update_grid()
    
    def _solve(self):
        if self.is_solving:
            return
        
        if self.solver_thread and self.solver_thread.isRunning():
            self.solver_thread.stop()
            return
        
        puzzle = self.grid.get_puzzle()
        
        if all(puzzle[r][c] == 0 for r in range(4) for c in range(4)):
            QMessageBox.warning(self, "Grille vide", "Veuillez entrer des valeurs avant de résoudre.")
            return
        
        self.is_solving = True
        self.btn_solve.setEnabled(False)
        self.btn_solve.setText("⏹ Arrêter")
        self.btn_solve.setObjectName("danger")
        self.btn_reset.setEnabled(False)
        self.btn_prev.setEnabled(False)
        self.btn_next.setEnabled(False)
        
        self.progress.setVisible(True)
        self.progress.setValue(0)
        
        delay = self._get_delay()
        
        self.solver_thread = SolverThread(puzzle, delay)
        self.solver_thread.step_updated.connect(self._on_step_updated)
        self.solver_thread.finished.connect(self._on_finished)
        self.solver_thread.start()
    
    def _on_step_updated(self, step, current, total):
        if current <= len(self.steps):
            self.steps.append(step)
            self.current_step = len(self.steps) - 1
            self._update_grid()
            self.progress.setMaximum(max(total, 1))
            self.progress.setValue(current)
            QApplication.processEvents()
    
    def _on_finished(self, success, steps):
        self.is_solving = False
        self.btn_solve.setEnabled(True)
        self.btn_reset.setEnabled(True)
        self.progress.setVisible(False)
        
        if success:
            self.btn_solve.setText("✅ Résolu")
            self.btn_solve.setObjectName("success")
        else:
            self.btn_solve.setText("❌ Échec")
            self.btn_solve.setObjectName("danger")
        
        self.btn_prev.setEnabled(True)
        self.btn_next.setEnabled(True)
        self._update_grid()
        QApplication.processEvents()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    font = QFont("Segoe UI", 9)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()