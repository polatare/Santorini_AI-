"""Plays a move (for a human or the AI): updates the game and animates it."""

from direct.interval.IntervalGlobal import Sequence, Func, Wait

from GUI.helpers import cell_name
from game import game_logic


class MoveRunner:
    def __init__(self, game):
        self.game = game

    def make_move(self, action):
        """action = (worker number, destination cell, build cell or None).

        game_logic.apply_action returns None for a winning move (no build),
        so in that case the new state is created here for display.
        """
        game, s = self.game, self.game.session
        current = s.state[2]
        idx = current * 2 + action[0]
        start = s.state[1][idx]

        new_state = game_logic.apply_action(s.state, action)
        if new_state is None:
            board, workers, _ = s.state
            new_workers = list(workers)
            new_workers[idx] = action[1]
            new_state = (board, tuple(new_workers), 1 - current)
        s.state = new_state

        s.busy = True
        game.highlights.set([])
        s.move_no += 1
        self._log_move(current, action, start)
        self._animate(idx, action, new_state)

    def _log_move(self, current, action, start):
        s = self.game.session
        prefix = "%d P%d W%d %s-%s" % (s.move_no, current + 1, action[0] + 1,
                                       cell_name(start), cell_name(action[1]))
        if action[2] is None:
            self.game.hud.log(prefix + " WIN")
        else:
            self.game.hud.log(prefix + " build " + cell_name(action[2]))

    def _animate(self, idx, action, new_state):
        game = self.game
        steps = []
        if game.board.worker_cells[idx] != action[1]:
            steps.append(game.workers.hop(idx, action[1]))
        else:
            steps.append(Wait(0.05))
        if action[2] is not None:
            steps.append(Func(game.board.set_level, action[2], new_state[0][action[2]], True))
            steps.append(Wait(0.55))
        steps.append(Func(self._move_done))
        Sequence(*steps).start()

    def _move_done(self):
        game, s = self.game, self.game.session
        s.busy = False
        if s.ptype[0] == "ai" and s.ptype[1] == "ai":      # short pause between AI moves
            game.base.taskMgr.doMethodLater(0.35, self._delayed_turn, "ai_delay",
                                            extraArgs=[s.token], appendTask=True)
        else:
            game.turns.begin_turn()

    def _delayed_turn(self, token, task):
        if token == self.game.session.token:
            self.game.turns.begin_turn()
        return task.done
