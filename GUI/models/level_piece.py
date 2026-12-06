"""One storey (level 1, 2 or 3) of a whitewashed Santorini house."""

from GUI.settings import LEVEL_H
from GUI.models.mesh import Mesh
from GUI.models.shapes import add_box

WIDTHS = {1: 0.92, 2: 0.78, 3: 0.64}
WALLS = {1: (0.96, 0.95, 0.91, 1), 2: (0.95, 0.92, 0.85, 1), 3: (0.94, 0.89, 0.78, 1)}


def make_level_piece(level):
    m = Mesh("level%d" % level)
    w = WIDTHS[level]
    add_box(m, 0, 0, 0, w, w, LEVEL_H - 0.04, WALLS[level])                   # walls
    add_box(m, 0, 0, LEVEL_H - 0.04, w + 0.05, w + 0.05, 0.04,
            (0.80, 0.74, 0.62, 1), top_color=(0.86, 0.81, 0.70, 1))           # roof edge
    add_box(m, 0, -w / 2 - 0.003, 0.12, 0.18, 0.012, 0.20, (0.18, 0.33, 0.56, 1))  # window
    return m.node()
