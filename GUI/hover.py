"""Shows the tile under the mouse and describes it in the bottom-left text."""

from GUI.settings import PLAYER_NAMES
from GUI.helpers import cell_name


class Hover:
    def __init__(self, session, board, picker, highlights, hud, camera):
        self.session = session
        self.board = board
        self.picker = picker
        self.highlights = highlights
        self.hud = hud
        self.camera = camera

    def update(self):
        s = self.session
        s.hover_cell = None
        if not s.menu_open and not self.camera.is_orbiting:
            s.hover_cell = self.picker.pick()
        if s.hover_cell is not None and not s.busy:
            self.highlights.show_hover(s.hover_cell)
            self.hud.bar.hover_text.setText(self._describe(s.hover_cell))
        else:
            self.highlights.hide_hover()
            self.hud.bar.hover_text.setText("")

    def _describe(self, cell):
        level = self.board.disp_level[cell]
        workers_here = [i for i, c in enumerate(self.board.worker_cells) if c == cell]
        what = "dome" if level >= 4 else ("level %d" % level if level else "ground")
        who = (" - %s worker" % PLAYER_NAMES[workers_here[0] // 2]) if workers_here else ""
        return "%s  %s%s" % (cell_name(cell), what, who)
