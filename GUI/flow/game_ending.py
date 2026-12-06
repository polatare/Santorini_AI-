"""What happens when somebody wins."""

from panda3d.core import Point3
from direct.interval.IntervalGlobal import Sequence, Wait, LerpPosInterval

from GUI.settings import PLAYER_NAMES, PLAYER_RGB, GOLD


class GameEnding:
    def __init__(self, game):
        self.game = game

    def end_game(self, winner, reason):
        game, s = self.game, self.game.session
        s.phase = "over"
        s.stage = None
        s.busy = False
        board, workers, _ = s.state
        winner_cells = [workers[winner * 2 + i] for i in range(2)]
        on_tower = [c for c in winner_cells if board[c] == 3]
        game.highlights.set([(c, "winner") for c in (on_tower or winner_cells)[:1]])
        game.hud.set_status("Game over", reason, GOLD)
        self._show_banner(winner, reason)
        game.hud.log("Winner: Player %d (%s)" % (winner + 1, PLAYER_NAMES[winner]))
        self._celebrate(winner)
        game.hud.refresh()

    def _show_banner(self, winner, reason):
        s = self.game.session
        if s.cfg["mode"] == "hva":
            headline = "YOU WIN!" if s.ptype[winner] == "human" else "AI WINS"
        else:
            headline = "PLAYER %d WINS" % (winner + 1)
        color = PLAYER_RGB[winner] + (1,) if sum(PLAYER_RGB[winner]) > 1.8 else GOLD
        detail = "%s (%s) - %s" % (s.player_label(winner), PLAYER_NAMES[winner], reason)
        self.game.hud.game_over.set(headline, detail, color)
        self.game.hud.game_over.show()

    def _celebrate(self, winner):
        """The winning worker jumps up and down."""
        game, s = self.game, self.game.session
        board, workers, _ = s.state
        idx = winner * 2 + (0 if board[workers[winner * 2]] == 3 else 1)
        node = game.workers.nodes[idx]
        if node:
            base = node.getPos()
            up = Point3(base.x, base.y, base.z + 0.5)
            s.celebrate = Sequence(
                LerpPosInterval(node, 0.28, up, blendType="easeOut"),
                LerpPosInterval(node, 0.28, base, blendType="easeIn"),
                Wait(0.08))
            s.celebrate.loop()
