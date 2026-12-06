#!/usr/bin/env python3
"""Santorini 3D - run this file to start the game (kiosk / full-screen mode).

    pip install panda3d
    python main.py

Controls
    Left-drag / right-drag   orbit the camera
    Mouse wheel              zoom
    Left-click               select / move / build / place
    Backspace                undo the current selection step
    R                        reset camera
    Esc                      menu  (use "Quit" in the menu to close the game)
"""

import os
import sys

# make the project folders (game, algorithems, heuristic, GUI) importable
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from GUI.app import SantoriniApp


def main():
    SantoriniApp().run()


if __name__ == "__main__":
    main()
