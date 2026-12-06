"""Creates the text and buttons used by every HUD part (same font and style)."""

from panda3d.core import TextNode
from direct.gui.DirectGui import DirectButton, DGG
from direct.gui.OnscreenText import OnscreenText

from GUI.settings import CREAM, BTN


class WidgetFactory:
    def __init__(self, font):
        self.font = font

    def text(self, parent, text, pos, scale, fg=CREAM, align=TextNode.ALeft, wrap=None):
        options = dict(parent=parent, text=text, pos=pos, scale=scale, fg=fg, align=align,
                       mayChange=True, shadow=(0, 0, 0, 0.55))
        if self.font:
            options["font"] = self.font
        if wrap:
            options["wordwrap"] = wrap
        return OnscreenText(**options)

    def button(self, parent, text, pos, size, command, scale=0.05):
        w, h = size
        options = dict(parent=parent, text=text, text_scale=scale, text_fg=CREAM,
                       text_pos=(0, -scale * 0.3), frameSize=(-w / 2, w / 2, -h / 2, h / 2),
                       frameColor=BTN, relief=DGG.FLAT, pos=(pos[0], 0, pos[1]),
                       command=command, pressEffect=1, rolloverSound=None, clickSound=None)
        if self.font:
            options["text_font"] = self.font
        return DirectButton(**options)
