"""The worker (pawn) model."""

from GUI.models.mesh import Mesh
from GUI.models.shapes import add_frustum, add_sphere


def make_pawn(rgb):
    body = (rgb[0], rgb[1], rgb[2], 1)
    dark = (rgb[0] * 0.65, rgb[1] * 0.65, rgb[2] * 0.65, 1)
    m = Mesh("pawn")
    add_frustum(m, 0.21, 0.19, 0.0, 0.05, dark)        # foot
    add_frustum(m, 0.18, 0.09, 0.05, 0.36, body)       # body
    add_frustum(m, 0.14, 0.14, 0.38, 0.04, dark)       # collar
    add_sphere(m, 0, 0, 0.55, 0.14, body, lat=12, lon=20)  # head
    return m.node()
