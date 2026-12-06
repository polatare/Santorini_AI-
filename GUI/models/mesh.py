"""Mesh: a tiny helper to build a 3D model out of polygons."""

from panda3d.core import (Vec3, NodePath, Geom, GeomNode, GeomTriangles,
                          GeomVertexData, GeomVertexFormat, GeomVertexWriter)


class Mesh:
    def __init__(self, name="mesh"):
        self.name = name
        self.verts = []
        self.tris = []

    def poly(self, pts, normals, color):
        """Add a triangle/quad; the winding is fixed automatically."""
        pts = [Vec3(*p) for p in pts]
        normals = [Vec3(*n) for n in normals]
        avg = Vec3(0, 0, 0)
        for n in normals:
            avg += n
        facing = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if facing.dot(avg) < 0:
            pts.reverse()
            normals.reverse()
        base = len(self.verts)
        for p, n in zip(pts, normals):
            self.verts.append((p, n, color))
        for i in range(1, len(pts) - 1):
            self.tris.append((base, base + i, base + i + 1))

    def node(self):
        """Turn the collected polygons into a Panda3D NodePath."""
        vdata = GeomVertexData(self.name, GeomVertexFormat.getV3n3c4(), Geom.UHStatic)
        vdata.setNumRows(len(self.verts))
        vertex = GeomVertexWriter(vdata, "vertex")
        normal = GeomVertexWriter(vdata, "normal")
        color = GeomVertexWriter(vdata, "color")
        for p, n, c in self.verts:
            vertex.addData3(p)
            normal.addData3(n)
            color.addData4(*c)
        prim = GeomTriangles(Geom.UHStatic)
        for a, b, c in self.tris:
            prim.addVertices(a, b, c)
        geom = Geom(vdata)
        geom.addPrimitive(prim)
        geom_node = GeomNode(self.name)
        geom_node.addGeom(geom)
        return NodePath(geom_node)
