"""The start menu (also opened with Esc during a game)."""

from panda3d.core import TextNode
from direct.gui.DirectGui import DirectFrame, DGG

from GUI.settings import CREAM, MUTED
from GUI.hud.menu_options import MENU_OPTIONS

DISABLED_TEXT = (0.5, 0.55, 0.62, 1)


class Menu:
    def __init__(self, parent, widgets, session, on_start, on_resume, on_quit):
        self.session = session
        self.frame = DirectFrame(parent=parent, frameSize=(-0.95, 0.95, -0.80, 0.80),
                                 frameColor=(0.04, 0.09, 0.18, 0.93))
        widgets.text(self.frame, "SANTORINI", (0, 0.57), 0.17, CREAM, TextNode.ACenter)
        widgets.text(self.frame, "3D board  -  click an option to change it",
                     (0, 0.47), 0.04, MUTED, TextNode.ACenter)
        self.option_buttons = {}
        for i, (key, _, _) in enumerate(MENU_OPTIONS):
            self.option_buttons[key] = widgets.button(
                self.frame, "", (0, 0.30 - i * 0.135), (1.65, 0.105),
                lambda k=key: self._cycle(k))
        self.start_button = widgets.button(self.frame, "Start game", (-0.45, -0.56), (0.8, 0.12), on_start, 0.06)
        self.resume_button = widgets.button(self.frame, "Resume", (0.45, -0.56), (0.8, 0.12), on_resume, 0.06)
        self.quit_button = widgets.button(self.frame, "Quit", (0, -0.71), (0.8, 0.10), on_quit, 0.05)
        self.refresh()

    def show(self):
        self.frame.show()

    def hide(self):
        self.frame.hide()

    def _cycle(self, key):
        """Pick the next value of an option."""
        for option_key, _, choices in MENU_OPTIONS:
            if option_key == key:
                values = [value for value, _ in choices]
                current = values.index(self.session.cfg[key])
                self.session.cfg[key] = values[(current + 1) % len(values)]
        self.refresh()

    def _relevant(self):
        """Which options matter for the chosen mode."""
        mode = self.session.cfg["mode"]
        return {"mode": True, "human_side": mode == "hva",
                "algo": mode != "hvh", "heur": mode != "hvh", "depth": mode != "hvh"}

    def refresh(self):
        relevant = self._relevant()
        for key, label, choices in MENU_OPTIONS:
            button = self.option_buttons[key]
            button["text"] = "%s:  %s" % (label, dict(choices)[self.session.cfg[key]])
            button["state"] = DGG.NORMAL if relevant[key] else DGG.DISABLED
            button["text_fg"] = CREAM if relevant[key] else DISABLED_TEXT
        if self.session.phase == "none":          # no game yet: only "Start game"
            self.resume_button.hide()
            self.start_button.setPos(0, 0, -0.56)
        else:
            self.resume_button.show()
            self.start_button.setPos(-0.45, 0, -0.56)
