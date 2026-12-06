"""The banner at the top centre that tells the player what to do."""

from panda3d.core import TextNode
from direct.gui.DirectGui import DirectFrame

from GUI.settings import PANEL, MUTED, CREAM


class StatusBanner:
    def __init__(self, parent, widgets):
        self.frame = DirectFrame(parent=parent, frameSize=(-0.62, 0.62, -0.215, 0),
                                 pos=(0, 0, -0.03), frameColor=PANEL)
        self.title = widgets.text(self.frame, "", (0, -0.085), 0.056, align=TextNode.ACenter, wrap=21)
        self.detail = widgets.text(self.frame, "", (0, -0.16), 0.038, MUTED, TextNode.ACenter, wrap=31)

    def set(self, title, detail="", fg=CREAM):
        self.title.setText(title)
        self.title["fg"] = fg
        self.detail.setText(detail)

    def set_title(self, title):
        self.title.setText(title)
