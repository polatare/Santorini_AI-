"""The big "YOU WIN" style banner shown when the game ends."""

from panda3d.core import TextNode
from direct.gui.DirectGui import DirectFrame

from GUI.settings import PANEL, GOLD, CREAM


class GameOverBanner:
    def __init__(self, parent, widgets):
        self.frame = DirectFrame(parent=parent, frameSize=(-0.7, 0.7, -0.17, 0.17),
                                 pos=(0, 0, 0.60), frameColor=PANEL)
        self.headline = widgets.text(self.frame, "", (0, 0.035), 0.1, GOLD, TextNode.ACenter)
        self.detail = widgets.text(self.frame, "", (0, -0.09), 0.042, CREAM, TextNode.ACenter)
        self.frame.hide()

    def set(self, headline, detail, color):
        self.headline.setText(headline)
        self.headline["fg"] = color
        self.detail.setText(detail)

    def show(self):
        self.frame.show()

    def hide(self):
        self.frame.hide()
