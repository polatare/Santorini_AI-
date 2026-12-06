"""The four workers: creating them, moving them and removing them."""

from panda3d.core import Point3
from direct.interval.IntervalGlobal import LerpPosInterval, LerpFunc

from GUI.settings import PLAYER_RGB, SIZE
from GUI.helpers import cell_xy, level_top
from GUI.models.pawn import make_pawn
from GUI.models.shadow import make_blob_shadow


class Workers:
    def __init__(self, render, board):
        self.render = render
        self.board = board
        self.nodes = [None] * 4
        self.pawn_proto = [make_pawn(PLAYER_RGB[0]), make_pawn(PLAYER_RGB[1])]
        self.shadow_proto = make_blob_shadow()

    def rest_point(self, cell):
        """Where a worker stands on a cell (on top of the tower)."""
        x, y = cell_xy(cell)
        return Point3(x, y, level_top(self.board.disp_level[cell]))

    def spawn(self, idx, cell, drop=True):
        node = self.pawn_proto[idx // 2].copyTo(self.render)
        self.shadow_proto.copyTo(node).setZ(0.012)
        rest = self.rest_point(cell)
        node.setPos(rest)
        if drop:
            node.setZ(rest.z + 2.2)
            LerpPosInterval(node, 0.45, rest, blendType="easeIn").start()
        self.nodes[idx] = node
        self.board.worker_cells[idx] = cell
        self.board.changed(cell)

    def hop(self, idx, cell):
        """Return an interval that makes worker `idx` hop to `cell`."""
        node = self.nodes[idx]
        old = self.board.worker_cells[idx]
        start = node.getPos()
        end = self.rest_point(cell)
        duration = 0.30 + 0.06 * (end - start).length()

        def step(t):
            pos = start + (end - start) * t
            pos.setZ(pos.getZ() + 0.55 * 4 * t * (1 - t))     # little jump arc
            node.setPos(pos)

        self.board.worker_cells[idx] = cell
        self.board.changed(old)
        self.board.changed(cell)
        return LerpFunc(step, fromData=0, toData=1, duration=duration, blendType="easeInOut")

    def clear(self):
        for node in self.nodes:
            if node:
                node.removeNode()
        self.nodes = [None] * 4
        self.board.worker_cells = [None] * 4
        for cell in range(SIZE * SIZE):
            self.board.changed(cell)
