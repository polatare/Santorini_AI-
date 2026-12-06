"""Code that runs on every frame: camera, blinking highlights, hover, AI dots."""

from direct.showbase.ShowBaseGlobal import globalClock


class FrameTask:
    def __init__(self, session, camera, highlights, hover, hud):
        self.session = session
        self.camera = camera
        self.highlights = highlights
        self.hover = hover
        self.hud = hud

    def run(self, task):
        s = self.session
        dt = min(globalClock.getDt(), 0.05)
        self.camera.update(dt, auto_spin=(s.menu_open or s.phase == "over"))

        now = globalClock.getFrameTime()
        self.highlights.pulse(now)
        self.hover.update()

        if s.stage == "ai":                              # animated "thinking..."
            self.hud.status.set_title("AI is thinking" + "." * (int(now * 2.5) % 4))
        return task.cont
