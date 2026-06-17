# Sudoku 4x4 Solver - Constraint Programming Demo

A complete Constraint Programming (CP) solver for 4×4 Sudoku puzzles with a professional dark-mode graphical interface.

---

## 📋 Overview

This project demonstrates the key concepts of **Constraint Satisfaction Problems (CSP)** and **Constraint Programming (CP)** through an interactive Sudoku solver:

- **Modeling**: Variables, domains, and constraints
- **Filtering**: Node consistency and AC-3 arc consistency
- **Search**: Backtracking with Forward Checking
- **Heuristics**: MRV (Minimum Remaining Values), Degree, and LCV (Least Constraining Value)
- **Visualization**: Step-by-step animated resolution

---

## 🧩 Features

- **Editable Grid**: Double-click any cell to enter a value (1–4)
- **Random Puzzle**: Generate random puzzles with varying difficulty
- **Step-by-Step Navigation**: Browse through every step of the resolution
- **Dynamic Animation**: Watch the solver work in real-time with adjustable speed
- **Human-Friendly Messages**: Clear explanations of what the solver is doing
- **Dark Mode Interface**: Modern, professional design
- **No Code Duplication**: Uses your existing `sudoku_solver.py` module

---

## 📦 Requirements

| Package | Version | Purpose |
|---------|---------|---------|
| **Python** | ≥ 3.8 | Runtime environment |
| **PyQt5** | ≥ 5.15 | Graphical interface |

---

## 🚀 Installation

### 1. Clone or download the project

```bash
git clone <https://github.com/Ledestin-gamavo/Sudoku-solver-GUI.git>
cd CSP_Solver