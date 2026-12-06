"""The bottom of the screen: hint line, hover info and the three buttons."""

from panda3d.core import TextNode
from GUI.settings import CREAM

HINT = "Drag: orbit    Wheel: zoom    Click: select    Backspace: undo step    Esc: menu"


class BottomBar:
    def __init__(self, center, left, widgets, on_menu, on_restart, on_reset_view):
        self.hint = widgets.text(center, HINT, (0, 0.215), 0.034, CREAM, TextNode.ACenter)
        self.hover_text = widgets.text(left, "", (0.05, 0.07), 0.042, CREAM)
        size = (0.38, 0.09)
        self.menu_button = widgets.button(center, "Menu", (-0.43, 0.09), size, on_menu)
        self.restart_button = widgets.button(center, "Restart", (0, 0.09), size, on_restart)
        self.view_button = widgets.button(center, "Reset view", (0.43, 0.09), size, on_reset_view)

    @property
    def parts(self):
        return [self.hint, self.hover_text, self.menu_button, self.restart_button, self.view_button]
