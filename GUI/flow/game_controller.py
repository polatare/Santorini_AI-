"""GameController: connects the board, workers, HUD and the game rules together."""

from GUI.flow.placement import Placement
from GUI.flow.turns import Turns
from GUI.flow.moves import MoveRunner
from GUI.flow.ai_player import AIPlayer
from GUI.flow.game_ending import GameEnding


class GameController:
    def __init__(self, base, session, board, workers, highlights, camera):
        self.base = base
        self.session = session
        self.board = board
        self.workers = workers
        self.highlights = highlights
        self.camera = camera
        self.hud = None                 # set by the app once the HUD exists

        self.placement = Placement(self)
        self.turns = Turns(self)
        self.moves = MoveRunner(self)
        self.ai = AIPlayer(self)
        self.ending = GameEnding(self)

    # ----------------------------------------------------------- new game
    def start_game(self):
        s = self.session
        for name in ("ai_poll", "ai_delay"):                 # stop old AI work
            for task in self.base.taskMgr.getTasksNamed(name):
                task.remove()
        s.new_game()
        self._clear_scene()
        self.hud.menu.hide()
        self.hud.show_all()
        self.reset_camera()
        names = {"hva": "Human vs AI", "hvh": "Human vs Human", "ava": "AI vs AI"}
        self.hud.log("New game: %s" % names[s.cfg["mode"]])
        self.placement.next()

    def _clear_scene(self):
        s = self.session
        self.board.clear()
        self.workers.clear()
        if s.celebrate:
            s.celebrate.finish()
            s.celebrate = None
        self.highlights.set([])
        self.hud.game_over.hide()

    # --------------------------------------------------------------- menu
    def toggle_menu(self):
        s = self.session
        s.menu_open = not s.menu_open
        if s.phase == "none":                  # no game yet: the menu stays open
            s.menu_open = True
        if s.menu_open:
            self.hud.menu.refresh()
            self.hud.menu.show()
            self.hud.hide_all()
        else:
            self.hud.menu.hide()
            self.hud.show_all(show_game_over=(s.phase == "over"))
        self.highlights.hide_hover()

    # ------------------------------------------------------------- camera
    def reset_camera(self):
        cfg = self.session.cfg
        second_side = cfg["mode"] == "hva" and cfg["human_side"] == 1
        self.camera.reset(flip=second_side)

    # ------------------------------------------------------------- clicks
    def on_click(self, picker):
        """Called when the player left-clicks the 3D scene."""
        s = self.session
        if s.menu_open or s.busy:
            return
        cell = picker.pick()
        if cell is None:
            if s.stage in ("select_dest", "select_build"):
                self.turns.undo_step()
            return
        self.turns.on_cell_click(cell)
