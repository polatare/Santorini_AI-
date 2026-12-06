"""The AI's turn: start the search, wait for the answer, play the move."""

import random
import threading

from GUI.settings import PLAYER_NAMES, GOLD
from GUI.ai_options import ALGORITHMS, HEURISTICS
from GUI.flow.ai_search import run_search
from game import game_logic


class AIPlayer:
    def __init__(self, game):
        self.game = game

    def start(self):
        game, s = self.game, self.game.session
        s.stage = "ai"
        game.highlights.set([])
        current = s.state[2]
        game.hud.set_status("AI is thinking", "%s - %s" % (PLAYER_NAMES[current], s.cfg["algo"]), GOLD)
        box = {"done": False}
        args = (s.state, ALGORITHMS[s.cfg["algo"]], HEURISTICS[s.cfg["heur"]], s.cfg["depth"], box)
        threading.Thread(target=run_search, args=args, daemon=True).start()
        game.base.taskMgr.add(self._poll, "ai_poll", extraArgs=[s.token, box, current], appendTask=True)

    def _poll(self, token, box, current, task):
        """Runs every frame until the search thread is finished."""
        game, s = self.game, self.game.session
        if token != s.token:
            return task.done
        if not box["done"]:
            return task.cont
        if box.get("ok") and box.get("action") in s.actions:
            action = box["action"]
            s.card_info[current] = "Last move: " + self._describe(box)
        else:
            reason = box.get("error") or "returned no valid action"
            action = self.fallback_action()
            s.card_info[current] = "! %s" % reason[:40]
            game.hud.log("! %s: %s" % (s.cfg["algo"], reason.split(" ")[0]))
            game.hud.log("  fallback move used")
            print("[GUI] the search failed (%s); a fallback move was played instead." % reason)
        game.moves.make_move(action)
        return task.done

    @staticmethod
    def _describe(box):
        """Text like '1.2s, 340 nodes, score 12'."""
        stats = box.get("stats") or {}
        note = "%.1fs" % box["time"]
        if "nodes" in stats:
            note += ", %d nodes" % stats["nodes"]
        if "score" in stats:
            score = stats["score"]
            note += ", score %s" % (round(score, 1) if isinstance(score, float) else score)
        return note

    def fallback_action(self):
        """Used only if the search fails: a winning move, else the best 1-move guess."""
        s = self.game.session
        for action in s.actions:
            if action[2] is None:
                return action
        heuristic = HEURISTICS[s.cfg["heur"]]
        current = s.state[2]
        best, best_score = None, -1e18
        for action in s.actions:
            try:
                score = heuristic(game_logic.apply_action(s.state, action), current)
            except Exception:
                score = 0
            score += random.random() * 1e-3          # random tie-break
            if score > best_score:
                best, best_score = action, score
        return best or random.choice(s.actions)
