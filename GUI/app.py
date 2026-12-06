"""SantoriniApp: builds every part of the GUI and connects them."""

from panda3d.core import AntialiasAttrib
from direct.showbase.ShowBase import ShowBase

from GUI.kiosk import apply_kiosk_settings
from GUI.scene.fonts import load_font
from GUI.scene.lights import setup_lights
from GUI.scene.environment import setup_environment
from GUI.scene.board import Board
from GUI.scene.workers import Workers
from GUI.scene.highlights import Highlights
from GUI.scene.picker import Picker
from GUI.scene.camera import CameraController
from GUI.hud.hud import Hud
from GUI.flow.session import Session
from GUI.flow.game_controller import GameController
from GUI.input_handler import InputHandler
from GUI.hover import Hover
from GUI.frame_task import FrameTask


class SantoriniApp(ShowBase):
    def __init__(self):
        apply_kiosk_settings()               # full-screen, no window border
        ShowBase.__init__(self)
        self.disableMouse()
        self.render.setAntialias(AntialiasAttrib.MAuto)

        font = load_font(self.loader)
        session = Session()

        # the 3D scene
        setup_environment(self)
        setup_lights(self.render)
        board = Board(self.render, font)
        workers = Workers(self.render, board)
        highlights = Highlights(self.render, board)
        picker = Picker(self, board)
        board.on_cell_changed = picker.refresh
        camera = CameraController(self)

        # the game logic and the HUD
        game = GameController(self, session, board, workers, highlights, camera)
        hud = Hud(self, session, font, game)
        game.hud = hud

        # mouse, keyboard and per-frame updates
        InputHandler(self, camera, picker, game)
        hover = Hover(session, board, picker, highlights, hud, camera)
        self.taskMgr.add(FrameTask(session, camera, highlights, hover, hud).run, "frame")

        hud.refresh()
        hud.hide_all()                       # only the menu is visible at the start
