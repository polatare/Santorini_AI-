"""The blue dome that closes a tower."""

import math
from GUI.models.mesh import Mesh
from GUI.models.shapes import add_frustum, add_sphere


def make_dome_piece():
    m = Mesh("dome")
    add_frustum(m, 0.33, 0.30, 0.0, 0.12, (0.95, 0.94, 0.90, 1))                      # base ring
    add_sphere(m, 0, 0, 0.12, 0.30, (0.13, 0.42, 0.82, 1), lat=10, lon=28,
               theta_max=math.pi / 2)                                                  # blue dome
    add_sphere(m, 0, 0, 0.12 + 0.30, 0.05, (0.97, 0.96, 0.92, 1), lat=6, lon=10)       # top knob
    return m.node()
