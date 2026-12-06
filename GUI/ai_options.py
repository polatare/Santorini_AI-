"""The AI algorithms and heuristics the menu can choose from."""

from algorithems import alphabeta, minimax
from heuristic import heuristic1, heuristic2

ALGORITHMS = {"alphabeta": alphabeta, "minimax": minimax}
HEURISTICS = {"heuristic1": heuristic1.evaluate, "heuristic2": heuristic2.evaluate}

ALGO_LABELS = {"alphabeta": "Alpha-Beta", "minimax": "Minimax"}
HEUR_LABELS = {"heuristic1": "Heuristic 1", "heuristic2": "Heuristic 2"}
