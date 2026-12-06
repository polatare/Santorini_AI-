"""The whole HUD: puts the parts together and shows / hides / refreshes them."""

from GUI.settings import CREAM
from GUI.hud.widgets import WidgetFactory
from GUI.hud.status_banner import StatusBanner
from GUI.hud.player_cards import PlayerCards
from GUI.hud.move_log import MoveLog
from GUI.hud.bottom_bar import BottomBar
from GUI.hud.game_over_banner import GameOverBanner
from GUI.hud.menu import Menu


class Hud:
    def __init__(self, base, session, font, game):
        """`game` provides the button actions (start, menu, restart, ...)."""
        self.session = session
        widgets = WidgetFactory(font)
        self.status = StatusBanner(base.a2dTopCenter, widgets)
        self.cards = PlayerCards(base.a2dTopLeft, widgets)
        self.log_panel = MoveLog(base.a2dTopRight, widgets)
        self.bar = BottomBar(base.a2dBottomCenter, base.a2dBottomLeft, widgets,
                             game.toggle_menu, game.start_game, game.reset_camera)
        self.game_over = GameOverBanner(base.aspect2d, widgets)
        self.menu = Menu(base.aspect2d, widgets, session,
                         game.start_game, game.toggle_menu, base.userExit)

    # ------------------------------------------------------- show and hide
    def _parts(self):
        return [self.status.frame, self.log_panel.frame] + self.bar.parts + self.cards.frames

    def show_all(self, show_game_over=False):
        for part in self._parts():
            part.show()
        if show_game_over:
            self.game_over.show()
        else:
            self.game_over.hide()

    def hide_all(self):
        for part in self._parts():
            part.hide()
        self.game_over.hide()

    # ------------------------------------------------------------- content
    def refresh(self):
        self.cards.refresh(self.session)
        self.log_panel.refresh(self.session.log_lines)

    def set_status(self, title, detail="", fg=CREAM):
        self.status.set(title, detail, fg)

    def log(self, text):
        self.session.log_lines.append(text)
        self.refresh()
