"""A flat translucent tile with a bright border (tinted when used)."""

from panda3d.core import TransparencyAttrib
from GUI.models.mesh import Mesh


def make_highlight():
    m = Mesh("highlight")
    up = [(0, 0, 1)] * 4
    o, i, z = 0.47, 0.37, 0.0                      # outer size, inner size, height
    fill, edge = (1, 1, 1, 0.30), (1, 1, 1, 0.95)
    m.poly([(-i, -i, z), (i, -i, z), (i, i, z), (-i, i, z)], up, fill)       # centre
    m.poly([(-o, -o, z), (o, -o, z), (o, -i, z), (-o, -i, z)], up, edge)     # 4 border strips
    m.poly([(-o, i, z), (o, i, z), (o, o, z), (-o, o, z)], up, edge)
    m.poly([(-o, -i, z), (-i, -i, z), (-i, i, z), (-o, i, z)], up, edge)
    m.poly([(i, -i, z), (o, -i, z), (o, i, z), (i, i, z)], up, edge)
    node = m.node()
    node.setLightOff()
    node.setTransparency(TransparencyAttrib.MAlpha)
    node.setDepthWrite(False)
    return node
