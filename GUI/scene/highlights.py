"""Coloured tile highlights (move / build / select) and the mouse-hover tile."""

import math
from GUI.settings import HL_COLORS
from GUI.helpers import cell_xy, level_top
from GUI.models.highlight_model import make_highlight


class Highlights:
    def __init__(self, render, board):
        self.board = board
        self.proto = make_highlight()
        self.root = render.attachNewNode("highlights")
        self.hover = self.proto.copyTo(render)
        self.hover.setColorScale(1, 1, 1, 0.55)
        self.hover.hide()

    def set(self, items):
        """items = [(cell, kind), ...] where kind is a key of HL_COLORS."""
        for child in self.root.getChildren():
            child.removeNode()
        for cell, kind in items:
            tile = self.proto.copyTo(self.root)
            x, y = cell_xy(cell)
            tile.setPos(x, y, level_top(self.board.disp_level[cell]) + 0.015)
            r, g, b = HL_COLORS[kind]
            tile.setColorScale(r, g, b, 1)

    def pulse(self, time):
        """Make the highlights softly blink."""
        self.root.setColorScale(1, 1, 1, 0.72 + 0.28 * math.sin(time * 5))

    def show_hover(self, cell):
        x, y = cell_xy(cell)
        self.hover.setPos(x, y, level_top(self.board.disp_level[cell]) + 0.02)
        self.hover.show()

    def hide_hover(self):
        self.hover.hide()
