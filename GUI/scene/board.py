"""The 5x5 board: tiles, coordinate labels and the towers built on the cells."""

from panda3d.core import Point3, TextNode
from direct.interval.IntervalGlobal import LerpPosInterval

from GUI.settings import SIZE, LEVEL_H
from GUI.helpers import cell_xy
from GUI.models.mesh import Mesh
from GUI.models.shapes import add_box
from GUI.models.level_piece import make_level_piece
from GUI.models.dome_piece import make_dome_piece

TILE_COLORS = ((0.80, 0.73, 0.62, 1), (0.72, 0.65, 0.54, 1))


class Board:
    def __init__(self, render, font):
        self.cell_roots = []                     # one node per cell
        self.disp_level = [0] * (SIZE * SIZE)    # levels currently shown
        self.pieces = [[] for _ in range(SIZE * SIZE)]
        self.worker_cells = [None] * 4           # cell of each worker (None = not placed)
        self.on_cell_changed = None              # called with a cell when its look changes
        self.proto = {1: make_level_piece(1), 2: make_level_piece(2),
                      3: make_level_piece(3), 4: make_dome_piece()}
        self._build_tiles(render)
        self._build_labels(render, font)

    # ---------------------------------------------------------------- build
    def _build_tiles(self, render):
        tiles = []
        for k, color in enumerate(TILE_COLORS):
            m = Mesh("tile%d" % k)
            add_box(m, 0, 0, -0.08, 0.95, 0.95, 0.08, color)
            tiles.append(m.node())
        for cell in range(SIZE * SIZE):
            row, col = divmod(cell, SIZE)
            root = render.attachNewNode("cell%d" % cell)
            x, y = cell_xy(cell)
            root.setPos(x, y, 0)
            tiles[(row + col) % 2].copyTo(root)
            self.cell_roots.append(root)

    def _build_labels(self, render, font):
        """Letters A-E and numbers 1-5 laid flat on the podium."""
        for i in range(SIZE):
            for text, x, y in (("ABCDE"[i], i - 2.0, -2.82), (str(i + 1), -2.82, 2.0 - i)):
                tn = TextNode("label")
                tn.setText(text)
                tn.setAlign(TextNode.ACenter)
                tn.setTextColor(0.97, 0.94, 0.86, 1)
                if font:
                    tn.setFont(font)
                label = render.attachNewNode(tn)
                label.setScale(0.34)
                label.setPos(x, y - 0.12, -0.085)
                label.setP(-90)
                label.setLightOff()

    # --------------------------------------------------------------- towers
    def has_worker(self, cell):
        return cell in self.worker_cells

    def changed(self, cell):
        if self.on_cell_changed:
            self.on_cell_changed(cell)

    def set_level(self, cell, level, animate):
        """Show `level` pieces on a cell (level 4 = dome)."""
        pieces = self.pieces[cell]
        while len(pieces) > level:
            pieces.pop().removeNode()
        while len(pieces) < level:
            i = len(pieces) + 1
            node = self.proto[i].copyTo(self.cell_roots[cell])
            z = (i - 1) * LEVEL_H if i <= 3 else 3 * LEVEL_H
            node.setZ(z)
            pieces.append(node)
            if animate:                                   # drop from the sky
                node.setZ(z + 2.4)
                LerpPosInterval(node, 0.42, Point3(0, 0, z), blendType="easeIn").start()
        self.disp_level[cell] = level
        self.changed(cell)

    def clear(self):
        """Remove every tower from the board."""
        for cell in range(SIZE * SIZE):
            self.set_level(cell, 0, False)
