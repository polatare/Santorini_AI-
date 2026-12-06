"""The soft round shadow under a worker."""

from panda3d.core import TransparencyAttrib
from GUI.models.mesh import Mesh
from GUI.models.shapes import add_disc


def make_blob_shadow():
    m = Mesh("blob")
    add_disc(m, 0.30, 0.0, (0, 0, 0, 0.38), (0, 0, 0, 0.0), segs=24)
    node = m.node()
    node.setLightOff()
    node.setTransparency(TransparencyAttrib.MAlpha)
    node.setDepthWrite(False)
    return node
