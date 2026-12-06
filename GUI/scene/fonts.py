"""Finds a nice system font (returns None if nothing is found)."""

import os
from panda3d.core import Filename

FONT_PATHS = [
    "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def load_font(loader):
    for path in FONT_PATHS:
        if not os.path.exists(path):
            continue
        try:
            font = loader.loadFont(Filename.fromOsSpecific(path))
            if font and font.isValid():
                font.setPixelsPerUnit(90)
                font.setPageSize(512, 512)
                return font
        except Exception:
            pass
    return None
