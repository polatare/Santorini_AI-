"""The start of a game: each player places two workers on the board."""

import random
from direct.interval.IntervalGlobal import Sequence, Func, Wait

from GUI.settings import SIZE, PLAYER_NAMES, GOLD
from GUI.helpers import cell_name


class Placement:
    def __init__(self, game):
        self.game = game

    def next(self):
        """Ask the next player (human or AI) to place a worker."""
        game, s = self.game, self.game.session
        if s.place_k >= 4:
            game.turns.begin_play()
            return
        idx = s.place_order[s.place_k]
        p = idx // 2
        number = 1 if s.place_k < 2 else 2
        game.hud.refresh()
        if s.ptype[p] == "human":
            s.stage = "place"
            free = [c for c in range(SIZE * SIZE) if c not in s.placed]
            game.highlights.set([(c, "place") for c in free])
            game.hud.set_status("%s: place worker %d of 2" % (s.player_label(p), number),
                                "Click any free tile - %s workers" % PLAYER_NAMES[p], GOLD)
        else:
            s.stage = "ai"
            game.highlights.set([])
            game.hud.set_status("%s is placing a worker..." % s.player_label(p))
            game.base.taskMgr.doMethodLater(0.55, self._ai_place, "ai_delay",
                                            extraArgs=[s.token], appendTask=True)

    def _ai_place(self, token, task):
        s = self.game.session
        if token != s.token:
            return task.done
        free = [c for c in range(SIZE * SIZE) if c not in s.placed]
        inner = [c for c in free if 1 <= c // SIZE <= 3 and 1 <= c % SIZE <= 3]
        self.place_worker(random.choice(inner or free))
        return task.done

    def place_worker(self, cell):
        game, s = self.game, self.game.session
        idx = s.place_order[s.place_k]
        s.placed[idx] = cell
        game.workers.spawn(idx, cell)
        game.hud.log("P%d places on %s" % (idx // 2 + 1, cell_name(cell)))
        s.place_k += 1
        game.highlights.set([])
        s.busy = True
        Sequence(Wait(0.55), Func(self._placed_done)).start()

    def _placed_done(self):
        self.game.session.busy = False
        self.next()
