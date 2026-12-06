"""The choices shown in the menu: (config key, label, [(value, text), ...])."""

MENU_OPTIONS = [
    ("mode", "Mode", [("hva", "Human vs AI"), ("hvh", "Human vs Human"), ("ava", "AI vs AI")]),
    ("human_side", "You play", [(0, "First (Coral)"), (1, "Second (Violet)")]),
    ("algo", "Algorithm", [("alphabeta", "Alpha-Beta"), ("minimax", "Minimax")]),
    ("heur", "Heuristic", [("heuristic1", "Heuristic 1 - height, climb, threats"),
                           ("heuristic2", "Heuristic 2 - mobility, blocking")]),
    ("depth", "Search depth", [(d, str(d)) for d in range(1, 6)]),
]
