"""Session: all the information about the game being played right now."""


class Session:
    def __init__(self):
        # chosen in the menu
        self.cfg = {"mode": "hva", "human_side": 0, "algo": "alphabeta",
                    "heur": "heuristic1", "depth": 3}
        self.phase = "none"        # none | placement | play | over
        self.stage = None          # place | select_worker | select_dest | select_build | ai
        self.menu_open = True
        self.busy = False          # True while an animation is playing
        self.token = 0             # changes on every new game (cancels old AI work)
        self.ptype = ["human", "ai"]
        self.celebrate = None      # the winner's jumping animation

        self.state = None          # (board, workers, current_player)
        self.actions = []          # legal moves for the current player
        self.sel_w = None          # chosen worker (0 or 1)
        self.sel_dest = None       # chosen destination cell

        self.placed = [None] * 4   # start cell of each worker
        self.place_order = [0, 2, 1, 3]
        self.place_k = 0

        self.move_no = 0
        self.log_lines = []
        self.card_info = ["", ""]
        self.hover_cell = None

    def new_game(self):
        """Reset everything except the menu choices."""
        self.token += 1
        self.state = None
        self.actions = []
        self.placed = [None] * 4
        self.place_k = 0
        self.sel_w = self.sel_dest = None
        self.busy = False
        self.move_no = 0
        self.log_lines = []
        self.card_info = ["", ""]
        self.phase = "placement"
        self.menu_open = False
        self._set_player_types()

    def _set_player_types(self):
        mode = self.cfg["mode"]
        if mode == "hva":
            human = self.cfg["human_side"]
            self.ptype = ["human" if p == human else "ai" for p in (0, 1)]
        elif mode == "hvh":
            self.ptype = ["human", "human"]
        else:
            self.ptype = ["ai", "ai"]

    def player_label(self, p):
        """How a player is named in messages."""
        if self.cfg["mode"] == "hva":
            return "You" if self.ptype[p] == "human" else "AI"
        if self.cfg["mode"] == "ava":
            return "AI"
        return "Player %d" % (p + 1)
