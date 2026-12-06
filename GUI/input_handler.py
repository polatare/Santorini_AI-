"""Connects the mouse and keyboard to the game."""


class InputHandler:
    def __init__(self, base, camera, picker, game):
        self.camera = camera
        self.picker = picker
        self.game = game
        base.accept("mouse1", camera.press, [1])
        base.accept("mouse1-up", self._release, [1])
        base.accept("mouse3", camera.press, [3])
        base.accept("mouse3-up", self._release, [3])
        base.accept("wheel_up", camera.zoom, [-1])
        base.accept("wheel_down", camera.zoom, [1])
        base.accept("escape", game.toggle_menu)
        base.accept("r", game.reset_camera)
        base.accept("backspace", game.turns.undo_step)

    def _release(self, button):
        """A left click (not a drag) is sent to the game."""
        if self.camera.release(button):
            self.game.on_click(self.picker)
