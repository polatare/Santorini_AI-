"""Scene lighting: ambient light, a sun and a soft fill light."""

from panda3d.core import AmbientLight, DirectionalLight


def setup_lights(render):
    ambient = AmbientLight("amb")
    ambient.setColor((0.52, 0.52, 0.54, 1))
    render.setLight(render.attachNewNode(ambient))

    sun = DirectionalLight("sun")
    sun.setColor((0.74, 0.70, 0.60, 1))
    sun_np = render.attachNewNode(sun)
    sun_np.setHpr(-28, -40, 0)
    render.setLight(sun_np)

    fill = DirectionalLight("fill")
    fill.setColor((0.12, 0.16, 0.26, 1))
    fill_np = render.attachNewNode(fill)
    fill_np.setHpr(140, -25, 0)
    render.setLight(fill_np)
