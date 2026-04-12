"""
Gestion de la grille de jeu : placement, suppression, requêtes de cellules.
"""

from core.constants import GRID_ROWS, GRID_COLS


class Grid:
    """Grille 2D qui stocke les références aux défenseurs placés."""

    def __init__(self):
        self._cells = [[None] * GRID_COLS for _ in range(GRID_ROWS)]

    def reset(self):
        self._cells = [[None] * GRID_COLS for _ in range(GRID_ROWS)]

    # ── Lecture ────────────────────────────────────────────────

    def get(self, row, col) -> object:
        """Retourne le défenseur à (row, col) ou None."""
        return self._cells[row][col]

    def is_empty(self, row, col) -> bool:
        return self._cells[row][col] is None

    def is_valid(self, row, col) -> bool:
        return 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS

    def all_defenders(self):
        """Itérateur sur tous les défenseurs présents."""
        for row in self._cells:
            for cell in row:
                if cell is not None:
                    yield cell

    # ── Écriture ───────────────────────────────────────────────

    def place(self, row, col, defender) -> bool:
        """Place un défenseur. Retourne False si cellule occupée."""
        if not self.is_empty(row, col):
            return False
        self._cells[row][col] = defender
        return True

    def remove(self, row, col):
        """Retire le défenseur de la cellule et retourne l'objet."""
        defender = self._cells[row][col]
        self._cells[row][col] = None
        return defender
