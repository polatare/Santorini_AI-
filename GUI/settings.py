"""Look and feel: sizes, names and colours used everywhere in the GUI."""

from game import game_logic

SIZE = game_logic.SIZE
DOME = game_logic.DOME

LEVEL_H = 0.45                      # height of one building level
PLAYER_NAMES = ("Coral", "Violet")
PLAYER_RGB = ((0.89, 0.34, 0.20), (0.40, 0.27, 0.70))
HAZE = (0.80, 0.89, 0.95)           # sky / fog colour

PANEL = (0.04, 0.09, 0.18, 0.90)    # dark panel background
CREAM = (0.97, 0.94, 0.86, 1)       # normal text
MUTED = (0.70, 0.78, 0.88, 1)       # secondary text
GOLD = (1.0, 0.82, 0.30, 1)         # important text
WARN = (1.0, 0.66, 0.35, 1)         # warnings

# normal, pressed, rollover, disabled
BTN = ((0.13, 0.32, 0.60, 1), (0.08, 0.20, 0.40, 1),
       (0.22, 0.45, 0.80, 1), (0.20, 0.22, 0.28, 0.6))

# colours of the tile highlights
HL_COLORS = {
    "dest": (0.25, 0.90, 0.45),
    "win": (1.00, 0.84, 0.15),
    "build": (1.00, 0.52, 0.12),
    "select": (1.00, 0.97, 0.45),
    "movable": (0.30, 0.62, 1.00),
    "place": (0.20, 0.85, 0.85),
    "winner": (1.00, 0.84, 0.15),
}
