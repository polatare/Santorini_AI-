"""The two player cards at the top left."""

from direct.gui.DirectGui import DirectFrame

from GUI.settings import PANEL, MUTED, WARN, PLAYER_NAMES, PLAYER_RGB
from GUI.ai_options import ALGO_LABELS, HEUR_LABELS

ACTIVE_COLOR = (0.10, 0.20, 0.36, 0.92)


class PlayerCards:
    def __init__(self, parent, widgets):
        self.cards = []
        for p in (0, 1):
            frame = DirectFrame(parent=parent, frameSize=(0, 0.70, -0.25, 0),
                                pos=(0.04, 0, -0.04 - p * 0.29), frameColor=PANEL)
            DirectFrame(parent=frame, frameSize=(0, 0.018, -0.25, 0), frameColor=PLAYER_RGB[p] + (1,))
            DirectFrame(parent=frame, frameSize=(-0.03, 0.03, -0.03, 0.03), pos=(0.085, 0, -0.075),
                        frameColor=PLAYER_RGB[p] + (1,))
            name = widgets.text(frame, "", (0.15, -0.088), 0.056)
            who = widgets.text(frame, "", (0.05, -0.15), 0.037, MUTED)
            info = widgets.text(frame, "", (0.05, -0.205), 0.034, MUTED)
            self.cards.append(dict(frame=frame, name=name, who=who, info=info))

    @property
    def frames(self):
        return [card["frame"] for card in self.cards]

    def refresh(self, session):
        cfg = session.cfg
        ai_text = "%s / %s / depth %d" % (ALGO_LABELS[cfg["algo"]], HEUR_LABELS[cfg["heur"]], cfg["depth"])
        for p, card in enumerate(self.cards):
            card["name"].setText("Player %d - %s" % (p + 1, PLAYER_NAMES[p]))
            if session.phase == "none":
                card["who"].setText("")
            else:
                card["who"].setText("Human" if session.ptype[p] == "human" else "AI: " + ai_text)
            card["info"].setText(session.card_info[p])
            card["info"]["fg"] = WARN if session.card_info[p].startswith("!") else MUTED
            card["frame"]["frameColor"] = ACTIVE_COLOR if self._is_active(session, p) else PANEL

    @staticmethod
    def _is_active(session, p):
        if session.phase == "play" and session.state:
            return session.state[2] == p
        if session.phase == "placement":
            return session.place_order[min(session.place_k, 3)] // 2 == p
        return False
