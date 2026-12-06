"""Small helper functions for board cells."""

from GUI.settings import SIZE, LEVEL_H


def cell_name(cell):
    """0 -> 'A1', 1 -> 'B1', ..."""
    row, col = divmod(cell, SIZE)
    return "ABCDE"[col] + str(row + 1)


def cell_xy(cell):
    """World x, y of the centre of a cell."""
    row, col = divmod(cell, SIZE)
    return col - 2.0, 2.0 - row


def level_top(level):
    """Height of the top of a tower with this many levels."""
    return min(level, 3) * LEVEL_H
