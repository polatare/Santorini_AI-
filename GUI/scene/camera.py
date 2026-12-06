"""Orbit camera: drag to rotate, wheel to zoom, smooth movement."""

import math
from panda3d.core import Vec3, Point3

DRAG_LIMIT = 6          # pixels of movement before a click becomes a drag
HOME = (0.0, 52.0, 15.5)  # heading, pitch, distance


class CameraController:
    def __init__(self, base):
        self.base = base
        self.target = Vec3(0, 0, 0.5)
        self.h, self.p, self.d = HOME                 # current values
        self.goal_h, self.goal_p, self.goal_d = HOME  # values we are moving towards
        self.drag = None
        base.camLens.setFov(48)
        base.camLens.setNearFar(0.5, 400)
        self._place()

    # --------------------------------------------------------------- control
    def reset(self, flip=False):
        """Go back to the home view (flip = look from the other side)."""
        self.goal_h, self.goal_p, self.goal_d = HOME
        if flip:
            self.goal_h = 180.0

    def zoom(self, direction):
        self.goal_d = max(7.0, min(30.0, self.goal_d + direction * 1.2))

    def mouse_px(self):
        watcher = self.base.mouseWatcherNode
        if watcher is None or not watcher.hasMouse():
            return None
        m = watcher.getMouse()
        return m.getX() * self.base.win.getXSize() / 2, m.getY() * self.base.win.getYSize() / 2

    # -------------------------------------------------------------- dragging
    def press(self, button):
        px = self.mouse_px()
        if px:
            self.drag = {"btn": button, "x": px[0], "y": px[1], "moved": 0.0}

    def release(self, button):
        """Returns True if this was a simple left click (not a drag)."""
        d = self.drag
        if d and d["btn"] == button:
            self.drag = None
            return button == 1 and d["moved"] < DRAG_LIMIT
        return False

    @property
    def is_orbiting(self):
        return bool(self.drag and self.drag["moved"] >= DRAG_LIMIT)

    def _apply_drag(self):
        px = self.mouse_px()
        if not px:
            return
        dx, dy = px[0] - self.drag["x"], px[1] - self.drag["y"]
        self.drag["moved"] += abs(dx) + abs(dy)
        if self.drag["moved"] >= DRAG_LIMIT or self.drag["btn"] == 3:
            self.goal_h -= dx * 0.30
            self.h -= dx * 0.30
            self.goal_p = max(14.0, min(88.0, self.goal_p + dy * 0.25))
            self.p = max(14.0, min(88.0, self.p + dy * 0.25))
        self.drag["x"], self.drag["y"] = px

    # ---------------------------------------------------------------- update
    def update(self, dt, auto_spin=False):
        k = min(1.0, dt * 9)
        if self.drag:
            self._apply_drag()
        if auto_spin:                       # slow spin while in the menu / game over
            self.goal_h += dt * 7
            self.h += dt * 7
        self.h += (self.goal_h - self.h) * k
        self.p += (self.goal_p - self.p) * k
        self.d += (self.goal_d - self.d) * k
        self._place()

    def _place(self):
        h, p = math.radians(self.h), math.radians(self.p)
        offset = Vec3(math.sin(h) * math.cos(p), -math.cos(h) * math.cos(p), math.sin(p)) * self.d
        self.base.camera.setPos(self.target + offset)
        self.base.camera.lookAt(Point3(self.target))
