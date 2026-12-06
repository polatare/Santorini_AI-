"""Sky colour, fog, the sea and the stone podium under the board."""

from panda3d.core import Fog
from GUI.settings import HAZE
from GUI.models.mesh import Mesh
from GUI.models.shapes import add_box, add_disc


def setup_environment(base):
    base.setBackgroundColor(*HAZE)
    _add_fog(base.render)
    _add_sea(base.render)
    _add_podium(base.render)


def _add_fog(render):
    fog = Fog("haze")
    fog.setColor(*HAZE)
    fog.setLinearRange(40, 120)
    render.setFog(fog)


def _add_sea(render):
    m = Mesh("sea")
    add_disc(m, 90, -1.25, (0.14, 0.50, 0.80, 1), (0.05, 0.27, 0.58, 1), segs=64)
    sea = m.node()
    sea.setLightOff()
    sea.reparentTo(render)


def _add_podium(render):
    m = Mesh("podium")
    add_box(m, 0, 0, -1.25, 6.3, 6.3, 0.65, (0.60, 0.53, 0.45, 1), top_color=(0.66, 0.59, 0.50, 1))
    add_box(m, 0, 0, -0.60, 5.55, 5.55, 0.51, (0.62, 0.55, 0.46, 1), top_color=(0.58, 0.51, 0.42, 1))
    m.node().reparentTo(render)
