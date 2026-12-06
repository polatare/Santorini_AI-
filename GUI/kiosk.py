"""Kiosk mode: a borderless full-screen window that covers the whole display."""

from panda3d.core import GraphicsPipeSelection, loadPrcFileData


def screen_size():
    """Width and height of the display (falls back to Full HD)."""
    try:
        pipe = GraphicsPipeSelection.getGlobalPtr().makeDefaultPipe()
        width, height = pipe.getDisplayWidth(), pipe.getDisplayHeight()
        if width > 0 and height > 0:
            return width, height
    except Exception:
        pass
    return 1920, 1080


def apply_kiosk_settings():
    """Must be called before the window is created."""
    width, height = screen_size()
    loadPrcFileData("", "\n".join([
        "window-title Santorini 3D",
        "fullscreen true",
        "undecorated true",
        "win-origin 0 0",
        "win-size %d %d" % (width, height),
        "framebuffer-multisample 1",
        "multisamples 4",
        "sync-video 1",
    ]))
