"""Basic shapes (box, cone/cylinder, sphere, disc) added to a Mesh."""

import math
from panda3d.core import Vec3


def add_box(m, cx, cy, z0, sx, sy, h, color, top_color=None):
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy - sy / 2, cy + sy / 2
    z1 = z0 + h
    top_color = top_color or color
    m.poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], [(1, 0, 0)] * 4, color)
    m.poly([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], [(-1, 0, 0)] * 4, color)
    m.poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], [(0, 1, 0)] * 4, color)
    m.poly([(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], [(0, -1, 0)] * 4, color)
    m.poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], [(0, 0, 1)] * 4, top_color)


def add_frustum(m, r0, r1, z0, h, color, segs=24, cap=True):
    """A cylinder (r0 == r1) or a cone slice (bottom radius r0, top radius r1)."""
    slope = (r0 - r1) / h
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        n0 = Vec3(math.cos(a0), math.sin(a0), slope)
        n1 = Vec3(math.cos(a1), math.sin(a1), slope)
        n0.normalize()
        n1.normalize()
        p = [(r0 * math.cos(a0), r0 * math.sin(a0), z0),
             (r0 * math.cos(a1), r0 * math.sin(a1), z0),
             (r1 * math.cos(a1), r1 * math.sin(a1), z0 + h),
             (r1 * math.cos(a0), r1 * math.sin(a0), z0 + h)]
        m.poly(p, [n0, n1, n1, n0], color)
        if cap and r1 > 0:
            m.poly([(0, 0, z0 + h), p[3], p[2]], [(0, 0, 1)] * 3, color)


def add_sphere(m, cx, cy, cz, r, color, lat=14, lon=24, theta_max=math.pi):
    def point(theta, phi):
        n = (math.sin(theta) * math.cos(phi), math.sin(theta) * math.sin(phi), math.cos(theta))
        return (cx + r * n[0], cy + r * n[1], cz + r * n[2]), n

    for i in range(lat):
        t0 = theta_max * i / lat
        t1 = theta_max * (i + 1) / lat
        for j in range(lon):
            p0 = 2 * math.pi * j / lon
            p1 = 2 * math.pi * (j + 1) / lon
            (a, na), (b, nb) = point(t0, p0), point(t0, p1)
            (c, nc), (d, nd) = point(t1, p1), point(t1, p0)
            if i == 0:
                m.poly([a, c, d], [na, nc, nd], color)
            else:
                m.poly([a, b, c, d], [na, nb, nc, nd], color)


def add_disc(m, r, z, center_color, edge_color, segs=48):
    """A flat circle with a colour fade from the centre to the edge."""
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        base = len(m.verts)
        m.verts.append((Vec3(0, 0, z), Vec3(0, 0, 1), center_color))
        m.verts.append((Vec3(r * math.cos(a1), r * math.sin(a1), z), Vec3(0, 0, 1), edge_color))
        m.verts.append((Vec3(r * math.cos(a0), r * math.sin(a0), z), Vec3(0, 0, 1), edge_color))
        m.tris.append((base, base + 1, base + 2))
