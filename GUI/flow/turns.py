"""A human turn: choose a worker, choose where to move, choose where to build."""

from direct.interval.IntervalGlobal import Sequence, Func

from GUI.settings import PLAYER_NAMES, GOLD
from game import game_logic


class Turns:
    def __init__(self, game):
        self.game = game

    # --------------------------------------------------------- start a turn
    def begin_play(self):
        s = self.game.session
        s.state = game_logic.create_state(*s.placed)
        s.phase = "play"
        self.game.hud.log("Game on - Player 1 starts")
        self.begin_turn()

    def begin_turn(self):
        game, s = self.game, self.game.session
        winner = game_logic.get_winner(s.state)
        if winner is not None:
            game.ending.end_game(winner, "climbed onto a level-3 tower")
            return
        s.actions = game_logic.get_actions(s.state)
        current = s.state[2]
        if not s.actions:
            game.ending.end_game(1 - current, "%s has no legal move" % PLAYER_NAMES[current])
            return
        game.hud.refresh()
        if s.ptype[current] == "human":
            s.sel_w = s.sel_dest = None
            s.stage = "select_worker"
            self.show_stage()
        else:
            game.ai.start()

    # -------------------------------------------------------- what to show
    def show_stage(self):
        game, s = self.game, self.game.session
        current = s.state[2]
        who = s.player_label(current)
        workers = s.state[1]
        items = []
        if s.stage == "select_worker":
            movable = {a[0] for a in s.actions}
            items = [(workers[current * 2 + i], "movable") for i in movable]
            game.hud.set_status("%s: choose a worker" % who,
                                "Click one of your %s workers" % PLAYER_NAMES[current], GOLD)
        elif s.stage == "select_dest":
            items = [(workers[current * 2 + s.sel_w], "select")]
            for dest in sorted({a[1] for a in s.actions if a[0] == s.sel_w}):
                wins = any(a[0] == s.sel_w and a[1] == dest and a[2] is None for a in s.actions)
                items.append((dest, "win" if wins else "dest"))
            game.hud.set_status("%s: move" % who, "Green = move, gold = winning move", GOLD)
        elif s.stage == "select_build":
            items = [(s.sel_dest, "select")]
            for b in sorted({a[2] for a in s.actions if a[0] == s.sel_w and a[1] == s.sel_dest}):
                items.append((b, "build"))
            game.hud.set_status("%s: build" % who, "Orange = build here. Backspace undoes the move", GOLD)
        game.highlights.set(items)

    # ------------------------------------------------------------ clicking
    def on_cell_click(self, cell):
        s = self.game.session
        if s.stage == "place":
            if cell not in s.placed:
                self.game.placement.place_worker(cell)
            return
        if s.phase != "play" or s.stage not in ("select_worker", "select_dest", "select_build"):
            return
        if s.stage == "select_build":
            self._click_build(cell)
        else:
            self._click_worker_or_dest(cell)

    def _click_worker_or_dest(self, cell):
        game, s = self.game, self.game.session
        current = s.state[2]
        own = {s.state[1][current * 2 + i]: i for i in range(2)}   # cell -> worker number

        if cell in own and any(a[0] == own[cell] for a in s.actions):
            s.sel_w = own[cell]                    # picked (or re-picked) a worker
            s.stage = "select_dest"
            self.show_stage()
            return
        if s.stage != "select_dest":
            return
        if cell in {a[1] for a in s.actions if a[0] == s.sel_w}:
            if any(a[0] == s.sel_w and a[1] == cell and a[2] is None for a in s.actions):
                game.moves.make_move((s.sel_w, cell, None))      # winning move: no build
                return
            s.sel_dest = cell
            s.stage = "select_build"
            s.busy = True
            hop = game.workers.hop(current * 2 + s.sel_w, cell)
            Sequence(hop, Func(self._preview_done)).start()
            return
        s.sel_w = None                             # clicked somewhere else: go back
        s.stage = "select_worker"
        self.show_stage()

    def _click_build(self, cell):
        s = self.game.session
        if cell in {a[2] for a in s.actions if a[0] == s.sel_w and a[1] == s.sel_dest}:
            self.game.moves.make_move((s.sel_w, s.sel_dest, cell))
        else:
            self.undo_step()

    def _preview_done(self):
        self.game.session.busy = False
        self.show_stage()

    # ---------------------------------------------------------------- undo
    def undo_step(self):
        game, s = self.game, self.game.session
        if s.menu_open or s.busy or s.phase != "play":
            return
        if s.stage == "select_build":
            idx = s.state[2] * 2 + s.sel_w
            start = s.state[1][idx]
            s.busy = True
            s.sel_dest = None
            s.stage = "select_dest"
            Sequence(game.workers.hop(idx, start), Func(self._preview_done)).start()
        elif s.stage == "select_dest":
            s.sel_w = None
            s.stage = "select_worker"
            self.show_stage()
