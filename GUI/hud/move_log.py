"""The move log panel at the top right."""

from direct.gui.DirectGui import DirectFrame

from GUI.settings import PANEL, GOLD, CREAM

LINES_SHOWN = 15


class MoveLog:
    def __init__(self, parent, widgets):
        self.frame = DirectFrame(parent=parent, frameSize=(-0.78, 0, -0.84, 0),
                                 pos=(-0.04, 0, -0.04), frameColor=PANEL)
        widgets.text(self.frame, "Move log", (-0.74, -0.075), 0.05, GOLD)
        self.text = widgets.text(self.frame, "", (-0.74, -0.14), 0.036, CREAM, wrap=20)

    def refresh(self, lines):
        self.text.setText("\n".join(lines[-LINES_SHOWN:]))
