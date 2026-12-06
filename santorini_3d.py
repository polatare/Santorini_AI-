#!/usr/bin/env python3
"""
santorini_3d.py - a 3D GUI for the Santorini game.

Put this file in the project root, next to the `game/`, `algorithems/` and
`heuristic/` folders, then run:

    pip install panda3d
    python santorini_3d.py

This file only *uses* the existing project code (game.game_logic, the
alphabeta / minimax searches and heuristic1 / heuristic2). None of those
files are modified. Where the existing code misbehaves, the GUI catches the
problem and shows it on screen instead of changing the code (see the notes
on `Game.make_move` and `Game.ai_thread`).

Controls
    Left-drag / right-drag   orbit the camera
    Mouse wheel              zoom
    Left-click               select / move / build / place
    Backspace                undo the current selection step
    R                        reset camera
    Esc                      menu
"""

import math
import os
import random
import sys
import threading
import time
import traceback

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

# ---- the project's own code (used as-is) ----------------------------------
from game import game_logic
from algorithems import alphabeta, minimax
from heuristic import heuristic1, heuristic2

# ---- Panda3D ----------------------------------------------------------------
from panda3d.core import (
    loadPrcFileData, Vec3, Point3, NodePath, Geom, GeomNode, GeomTriangles,
    GeomVertexData, GeomVertexFormat, GeomVertexWriter, AmbientLight,
    DirectionalLight, TransparencyAttrib, AntialiasAttrib, CollisionTraverser,
    CollisionHandlerQueue, CollisionNode, CollisionRay, CollisionBox,
    BitMask32, TextNode, Fog, Filename,
)
from direct.showbase.ShowBase import ShowBase
from direct.gui.DirectGui import DirectFrame, DirectButton, DGG
from direct.gui.OnscreenText import OnscreenText
from direct.interval.IntervalGlobal import (
    Sequence, Func, Wait, LerpFunc, LerpPosInterval, Parallel,
)

SIZE = game_logic.SIZE
DOME = game_logic.DOME

ALGORITHMS = {"alphabeta": alphabeta, "minimax": minimax}
HEURISTICS = {"heuristic1": heuristic1.evaluate, "heuristic2": heuristic2.evaluate}

# ---- look & feel --------------------------------------------------------------
LEVEL_H = 0.45                         # height of one building level
PLAYER_NAMES = ("Coral", "Violet")
PLAYER_RGB = ((0.89, 0.34, 0.20), (0.40, 0.27, 0.70))
HAZE = (0.80, 0.89, 0.95)

PANEL = (0.04, 0.09, 0.18, 0.90)
CREAM = (0.97, 0.94, 0.86, 1)
MUTED = (0.70, 0.78, 0.88, 1)
GOLD = (1.0, 0.82, 0.30, 1)
WARN = (1.0, 0.66, 0.35, 1)
BTN = ((0.13, 0.32, 0.60, 1), (0.08, 0.20, 0.40, 1),
       (0.22, 0.45, 0.80, 1), (0.20, 0.22, 0.28, 0.6))

HL_COLORS = {
    "dest": (0.25, 0.90, 0.45),
    "win": (1.00, 0.84, 0.15),
    "build": (1.00, 0.52, 0.12),
    "select": (1.00, 0.97, 0.45),
    "movable": (0.30, 0.62, 1.00),
    "place": (0.20, 0.85, 0.85),
    "winner": (1.00, 0.84, 0.15),
}


def cell_name(c):
    r, col = divmod(c, SIZE)
    return "ABCDE"[col] + str(r + 1)


def cell_xy(c):
    r, col = divmod(c, SIZE)
    return col - 2.0, 2.0 - r


def level_top(level):
    return min(level, 3) * LEVEL_H


# =============================================================================
#  Procedural geometry (no external model files needed)
# =============================================================================
class Mesh:
    def __init__(self, name="mesh"):
        self.name = name
        self.verts = []
        self.tris = []

    def poly(self, pts, normals, color):
        """Add a triangle/quad; winding is fixed automatically."""
        pts = [Vec3(*p) for p in pts]
        normals = [Vec3(*n) for n in normals]
        avg = Vec3(0, 0, 0)
        for n in normals:
            avg += n
        g = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        if g.dot(avg) < 0:
            pts.reverse()
            normals.reverse()
        base = len(self.verts)
        for p, n in zip(pts, normals):
            self.verts.append((p, n, color))
        for i in range(1, len(pts) - 1):
            self.tris.append((base, base + i, base + i + 1))

    def node(self):
        vdata = GeomVertexData(self.name, GeomVertexFormat.getV3n3c4(), Geom.UHStatic)
        vdata.setNumRows(len(self.verts))
        vw = GeomVertexWriter(vdata, "vertex")
        nw = GeomVertexWriter(vdata, "normal")
        cw = GeomVertexWriter(vdata, "color")
        for p, n, c in self.verts:
            vw.addData3(p)
            nw.addData3(n)
            cw.addData4(*c)
        prim = GeomTriangles(Geom.UHStatic)
        for a, b, c in self.tris:
            prim.addVertices(a, b, c)
        geom = Geom(vdata)
        geom.addPrimitive(prim)
        gn = GeomNode(self.name)
        gn.addGeom(geom)
        return NodePath(gn)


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
    for i in range(lat):
        t0 = theta_max * i / lat
        t1 = theta_max * (i + 1) / lat
        for j in range(lon):
            p0 = 2 * math.pi * j / lon
            p1 = 2 * math.pi * (j + 1) / lon

            def pt(t, p):
                n = (math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t))
                return (cx + r * n[0], cy + r * n[1], cz + r * n[2]), n

            (a, na), (b, nb) = pt(t0, p0), pt(t0, p1)
            (c, nc), (d, nd) = pt(t1, p1), pt(t1, p0)
            if i == 0:
                m.poly([a, c, d], [na, nc, nd], color)
            else:
                m.poly([a, b, c, d], [na, nb, nc, nd], color)


def add_disc(m, r, z, center_color, edge_color, segs=48):
    for i in range(segs):
        a0 = 2 * math.pi * i / segs
        a1 = 2 * math.pi * (i + 1) / segs
        base = len(m.verts)
        m.verts.append((Vec3(0, 0, z), Vec3(0, 0, 1), center_color))
        m.verts.append((Vec3(r * math.cos(a1), r * math.sin(a1), z), Vec3(0, 0, 1), edge_color))
        m.verts.append((Vec3(r * math.cos(a0), r * math.sin(a0), z), Vec3(0, 0, 1), edge_color))
        m.tris.append((base, base + 1, base + 2))


def make_highlight():
    """Flat translucent tile with a bright border (tinted per use)."""
    m = Mesh("highlight")
    up = [(0, 0, 1)] * 4
    o, i = 0.47, 0.37
    z = 0.0
    fill, edge = (1, 1, 1, 0.30), (1, 1, 1, 0.95)
    m.poly([(-i, -i, z), (i, -i, z), (i, i, z), (-i, i, z)], up, fill)
    m.poly([(-o, -o, z), (o, -o, z), (o, -i, z), (-o, -i, z)], up, edge)
    m.poly([(-o, i, z), (o, i, z), (o, o, z), (-o, o, z)], up, edge)
    m.poly([(-o, -i, z), (-i, -i, z), (-i, i, z), (-o, i, z)], up, edge)
    m.poly([(i, -i, z), (o, -i, z), (o, i, z), (i, i, z)], up, edge)
    np_ = m.node()
    np_.setLightOff()
    np_.setTransparency(TransparencyAttrib.MAlpha)
    np_.setDepthWrite(False)
    return np_


def make_blob_shadow():
    m = Mesh("blob")
    add_disc(m, 0.30, 0.0, (0, 0, 0, 0.38), (0, 0, 0, 0.0), segs=24)
    np_ = m.node()
    np_.setLightOff()
    np_.setTransparency(TransparencyAttrib.MAlpha)
    np_.setDepthWrite(False)
    return np_


def make_level_piece(level):
    """One storey of a whitewashed Santorini house."""
    widths = {1: 0.92, 2: 0.78, 3: 0.64}
    walls = {1: (0.96, 0.95, 0.91, 1), 2: (0.95, 0.92, 0.85, 1), 3: (0.94, 0.89, 0.78, 1)}
    m = Mesh("level%d" % level)
    w = widths[level]
    add_box(m, 0, 0, 0, w, w, LEVEL_H - 0.04, walls[level])
    add_box(m, 0, 0, LEVEL_H - 0.04, w + 0.05, w + 0.05, 0.04, (0.80, 0.74, 0.62, 1),
            top_color=(0.86, 0.81, 0.70, 1))
    # a little window on the front face
    add_box(m, 0, -w / 2 - 0.003, 0.12, 0.18, 0.012, 0.20, (0.18, 0.33, 0.56, 1))
    return m.node()


def make_dome_piece():
    m = Mesh("dome")
    add_frustum(m, 0.33, 0.30, 0.0, 0.12, (0.95, 0.94, 0.90, 1))
    add_sphere(m, 0, 0, 0.12, 0.30, (0.13, 0.42, 0.82, 1), lat=10, lon=28, theta_max=math.pi / 2)
    add_sphere(m, 0, 0, 0.12 + 0.30, 0.05, (0.97, 0.96, 0.92, 1), lat=6, lon=10)
    return m.node()


def make_pawn(rgb):
    body = (rgb[0], rgb[1], rgb[2], 1)
    dark = (rgb[0] * 0.65, rgb[1] * 0.65, rgb[2] * 0.65, 1)
    m = Mesh("pawn")
    add_frustum(m, 0.21, 0.19, 0.0, 0.05, dark)
    add_frustum(m, 0.18, 0.09, 0.05, 0.36, body)
    add_frustum(m, 0.14, 0.14, 0.38, 0.04, dark)
    add_sphere(m, 0, 0, 0.55, 0.14, body, lat=12, lon=20)
    return m.node()


# =============================================================================
#  The application
# =============================================================================
class Game(ShowBase):
    PICK_MASK = BitMask32.bit(1)

    def __init__(self):
        loadPrcFileData("", "\n".join([
            "window-title Santorini 3D",
            "win-size 1280 800",
            "framebuffer-multisample 1",
            "multisamples 4",
            "sync-video 1",
        ]))
        ShowBase.__init__(self)
        self.disableMouse()
        self.render.setAntialias(AntialiasAttrib.MAuto)

        # ---- game / session state ----
        self.cfg = {"mode": "hva", "human_side": 0, "algo": "alphabeta",
                    "heur": "heuristic1", "depth": 3}
        self.phase = "none"          # none | placement | play | over
        self.stage = None            # select_worker | select_dest | select_build | place
        self.menu_open = True
        self.busy = False
        self.token = 0               # bumps on every new game; cancels stale AI results
        self.state = None
        self.actions = []
        self.ptype = ["human", "ai"]
        self.placed = [None] * 4
        self.place_order = [0, 2, 1, 3]
        self.place_k = 0
        self.sel_w = None
        self.sel_dest = None
        self.winner = None
        self.move_no = 0
        self.log_lines = []
        self.card_info = ["", ""]
        self.hover_cell = None
        self.celebrate = None

        # ---- display state ----
        self.disp_level = [0] * (SIZE * SIZE)
        self.pieces = [[] for _ in range(SIZE * SIZE)]
        self.view_cell = [None] * 4
        self.worker_nodes = [None] * 4

        self.font = self._load_font()
        self._build_scene()
        self._build_pickers()
        self._build_camera()
        self._build_hud()
        self._build_menu()

        self.accept("mouse1", self._on_down, [1])
        self.accept("mouse1-up", self._on_up, [1])
        self.accept("mouse3", self._on_down, [3])
        self.accept("mouse3-up", self._on_up, [3])
        self.accept("wheel_up", self._zoom, [-1])
        self.accept("wheel_down", self._zoom, [1])
        self.accept("escape", self.toggle_menu)
        self.accept("r", self.reset_camera)
        self.accept("backspace", self.undo_step)
        self.taskMgr.add(self._frame, "frame")

        self.refresh_hud()
        for w in self.hud_widgets():
            w.hide()

    # ------------------------------------------------------------------ setup
    def _load_font(self):
        candidates = [
            "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    font = self.loader.loadFont(Filename.fromOsSpecific(path))
                    if font and font.isValid():
                        font.setPixelsPerUnit(90)
                        font.setPageSize(512, 512)
                        return font
                except Exception:
                    pass
        return None

    def _build_scene(self):
        self.setBackgroundColor(*HAZE)

        amb = AmbientLight("amb")
        amb.setColor((0.52, 0.52, 0.54, 1))
        self.render.setLight(self.render.attachNewNode(amb))
        sun = DirectionalLight("sun")
        sun.setColor((0.74, 0.70, 0.60, 1))
        sun_np = self.render.attachNewNode(sun)
        sun_np.setHpr(-28, -40, 0)
        self.render.setLight(sun_np)
        fill = DirectionalLight("fill")
        fill.setColor((0.12, 0.16, 0.26, 1))
        fill_np = self.render.attachNewNode(fill)
        fill_np.setHpr(140, -25, 0)
        self.render.setLight(fill_np)

        fog = Fog("haze")
        fog.setColor(*HAZE)
        fog.setLinearRange(40, 120)
        self.render.setFog(fog)

        # sea
        m = Mesh("sea")
        add_disc(m, 90, -1.25, (0.14, 0.50, 0.80, 1), (0.05, 0.27, 0.58, 1), segs=64)
        sea = m.node()
        sea.setLightOff()
        sea.reparentTo(self.render)

        # stone podium
        m = Mesh("podium")
        add_box(m, 0, 0, -1.25, 6.3, 6.3, 0.65, (0.60, 0.53, 0.45, 1), top_color=(0.66, 0.59, 0.50, 1))
        add_box(m, 0, 0, -0.60, 5.55, 5.55, 0.51, (0.62, 0.55, 0.46, 1), top_color=(0.58, 0.51, 0.42, 1))
        m.node().reparentTo(self.render)

        # tiles
        self.cell_roots = []
        self.cell_cols = []
        tile_proto = []
        for k, col in enumerate(((0.80, 0.73, 0.62, 1), (0.72, 0.65, 0.54, 1))):
            mm = Mesh("tile%d" % k)
            add_box(mm, 0, 0, -0.08, 0.95, 0.95, 0.08, col)
            tile_proto.append(mm.node())
        for c in range(SIZE * SIZE):
            r, col = divmod(c, SIZE)
            root = self.render.attachNewNode("cell%d" % c)
            x, y = cell_xy(c)
            root.setPos(x, y, 0)
            tile_proto[(r + col) % 2].copyTo(root)
            self.cell_roots.append(root)

        # coordinate labels laid flat on the podium
        for i in range(SIZE):
            for text, x, y in (("ABCDE"[i], i - 2.0, -2.82), (str(i + 1), -2.82, 2.0 - i)):
                tn = TextNode("label")
                tn.setText(text)
                tn.setAlign(TextNode.ACenter)
                tn.setTextColor(0.97, 0.94, 0.86, 1)
                if self.font:
                    tn.setFont(self.font)
                np_ = self.render.attachNewNode(tn)
                np_.setScale(0.34)
                np_.setPos(x, y - 0.12, -0.085)
                np_.setP(-90)
                np_.setLightOff()

        # prototypes
        self.proto = {1: make_level_piece(1), 2: make_level_piece(2),
                      3: make_level_piece(3), 4: make_dome_piece()}
        self.pawn_proto = [make_pawn(PLAYER_RGB[0]), make_pawn(PLAYER_RGB[1])]
        self.blob_proto = make_blob_shadow()
        self.hl_proto = make_highlight()
        self.hl_root = self.render.attachNewNode("highlights")
        self.hover_np = self.hl_proto.copyTo(self.render)
        self.hover_np.setColorScale(1, 1, 1, 0.55)
        self.hover_np.hide()

    def _build_pickers(self):
        self.trav = CollisionTraverser()
        self.queue = CollisionHandlerQueue()
        cn = CollisionNode("mouse_ray")
        cn.setFromCollideMask(self.PICK_MASK)
        cn.setIntoCollideMask(BitMask32.allOff())
        self.ray = CollisionRay()
        cn.addSolid(self.ray)
        self.trav.addCollider(self.camera.attachNewNode(cn), self.queue)
        self.cell_cols = []
        for c in range(SIZE * SIZE):
            node = CollisionNode("cellcol")
            node.setIntoCollideMask(self.PICK_MASK)
            node.setFromCollideMask(BitMask32.allOff())
            np_ = self.cell_roots[c].attachNewNode(node)
            np_.setTag("cell", str(c))
            self.cell_cols.append(np_)
            self._update_collider(c)

    def _update_collider(self, c):
        h = max(0.25, level_top(self.disp_level[c]) + (0.8 if self._worker_on(c) else 0.0)
                + (0.45 if self.disp_level[c] >= 4 else 0.0))
        node = self.cell_cols[c].node()
        node.clearSolids()
        node.addSolid(CollisionBox(Point3(0, 0, h / 2 - 0.08), 0.48, 0.48, h / 2))

    def _worker_on(self, c):
        return any(v == c for v in self.view_cell)

    def _build_camera(self):
        self.cam_target = Vec3(0, 0, 0.5)
        self.home = (0.0, 52.0, 15.5)
        self.cam_h, self.cam_p, self.cam_d = self.home
        self.tgt_h, self.tgt_p, self.tgt_d = self.home
        self.drag = None
        self.camLens.setFov(48)
        self.camLens.setNearFar(0.5, 400)
        self._place_camera()

    def reset_camera(self):
        self.tgt_h, self.tgt_p, self.tgt_d = self.home
        if self.cfg["mode"] == "hva" and self.cfg["human_side"] == 1:
            self.tgt_h = 180.0

    # -------------------------------------------------------------------- HUD
    def _text(self, parent, text, pos, scale, fg=CREAM, align=TextNode.ALeft, wrap=None):
        kw = dict(parent=parent, text=text, pos=pos, scale=scale, fg=fg, align=align,
                  mayChange=True, shadow=(0, 0, 0, 0.55))
        if self.font:
            kw["font"] = self.font
        if wrap:
            kw["wordwrap"] = wrap
        return OnscreenText(**kw)

    def _button(self, parent, text, pos, size, cmd, scale=0.05):
        kw = dict(parent=parent, text=text, text_scale=scale, text_fg=CREAM,
                  text_pos=(0, -scale * 0.3), frameSize=(-size[0] / 2, size[0] / 2, -size[1] / 2, size[1] / 2),
                  frameColor=BTN, relief=DGG.FLAT, pos=(pos[0], 0, pos[1]), command=cmd,
                  pressEffect=1, rolloverSound=None, clickSound=None)
        if self.font:
            kw["text_font"] = self.font
        return DirectButton(**kw)

    def _build_hud(self):
        # status banner
        self.banner = DirectFrame(parent=self.a2dTopCenter, frameSize=(-0.62, 0.62, -0.215, 0),
                                  pos=(0, 0, -0.03), frameColor=PANEL)
        self.status_a = self._text(self.banner, "", (0, -0.085), 0.056, align=TextNode.ACenter, wrap=21)
        self.status_b = self._text(self.banner, "", (0, -0.16), 0.038, MUTED, TextNode.ACenter, wrap=31)

        # player cards
        self.cards = []
        for p in (0, 1):
            frame = DirectFrame(parent=self.a2dTopLeft, frameSize=(0, 0.70, -0.25, 0),
                                pos=(0.04, 0, -0.04 - p * 0.29), frameColor=PANEL)
            DirectFrame(parent=frame, frameSize=(0, 0.018, -0.25, 0), frameColor=PLAYER_RGB[p] + (1,))
            sw = DirectFrame(parent=frame, frameSize=(-0.03, 0.03, -0.03, 0.03), pos=(0.085, 0, -0.075),
                             frameColor=PLAYER_RGB[p] + (1,))
            name = self._text(frame, "", (0.15, -0.088), 0.056)
            who = self._text(frame, "", (0.05, -0.15), 0.037, MUTED)
            info = self._text(frame, "", (0.05, -0.205), 0.034, MUTED)
            self.cards.append(dict(frame=frame, name=name, who=who, info=info, swatch=sw))

        # move log
        self.log_panel = DirectFrame(parent=self.a2dTopRight, frameSize=(-0.78, 0, -0.84, 0),
                                     pos=(-0.04, 0, -0.04), frameColor=PANEL)
        self._text(self.log_panel, "Move log", (-0.74, -0.075), 0.05, GOLD)
        self.log_text = self._text(self.log_panel, "", (-0.74, -0.14), 0.036, CREAM, wrap=20)

        # bottom bar
        self.hint = self._text(
            self.a2dBottomCenter,
            "Drag: orbit    Wheel: zoom    Click: select    Backspace: undo step    Esc: menu",
            (0, 0.215), 0.034, CREAM, TextNode.ACenter)
        self.hover_text = self._text(self.a2dBottomLeft, "", (0.05, 0.07), 0.042, CREAM)
        self.btn_menu = self._button(self.a2dBottomCenter, "Menu", (-0.43, 0.09), (0.38, 0.09), self.toggle_menu)
        self.btn_restart = self._button(self.a2dBottomCenter, "Restart", (0, 0.09), (0.38, 0.09), self.start_game)
        self.btn_view = self._button(self.a2dBottomCenter, "Reset view", (0.43, 0.09), (0.38, 0.09), self.reset_camera)

        # game-over banner
        self.over_frame = DirectFrame(parent=self.aspect2d, frameSize=(-0.7, 0.7, -0.17, 0.17),
                                      pos=(0, 0, 0.60), frameColor=PANEL)
        self.over_a = self._text(self.over_frame, "", (0, 0.035), 0.1, GOLD, TextNode.ACenter)
        self.over_b = self._text(self.over_frame, "", (0, -0.09), 0.042, CREAM, TextNode.ACenter)
        self.over_frame.hide()

    MENU_OPTIONS = [
        ("mode", "Mode", [("hva", "Human vs AI"), ("hvh", "Human vs Human"), ("ava", "AI vs AI")]),
        ("human_side", "You play", [(0, "First (Coral)"), (1, "Second (Violet)")]),
        ("algo", "Algorithm", [("alphabeta", "Alpha-Beta"), ("minimax", "Minimax")]),
        ("heur", "Heuristic", [("heuristic1", "Heuristic 1 - height, climb, threats"),
                               ("heuristic2", "Heuristic 2 - mobility, blocking")]),
        ("depth", "Search depth", [(d, str(d)) for d in range(1, 6)]),
    ]

    def _build_menu(self):
        self.menu = DirectFrame(parent=self.aspect2d, frameSize=(-0.95, 0.95, -0.80, 0.80),
                                frameColor=(0.04, 0.09, 0.18, 0.93))
        self._text(self.menu, "SANTORINI", (0, 0.57), 0.17, CREAM, TextNode.ACenter)
        self._text(self.menu, "3D board  -  click an option to change it", (0, 0.47), 0.04, MUTED, TextNode.ACenter)
        self.menu_buttons = {}
        for i, (key, label, choices) in enumerate(self.MENU_OPTIONS):
            b = self._button(self.menu, "", (0, 0.30 - i * 0.135), (1.65, 0.105),
                             lambda k=key: self._cycle(k), scale=0.05)
            self.menu_buttons[key] = b
        self.btn_start = self._button(self.menu, "Start game", (-0.45, -0.62), (0.8, 0.12), self.start_game, 0.06)
        self.btn_resume = self._button(self.menu, "Resume", (0.45, -0.62), (0.8, 0.12), self.toggle_menu, 0.06)
        self._refresh_menu()

    def _cycle(self, key):
        for k, _, choices in self.MENU_OPTIONS:
            if k == key:
                vals = [v for v, _ in choices]
                self.cfg[k] = vals[(vals.index(self.cfg[k]) + 1) % len(vals)]
        self._refresh_menu()

    def _refresh_menu(self):
        mode = self.cfg["mode"]
        relevant = {"mode": True, "human_side": mode == "hva",
                    "algo": mode != "hvh", "heur": mode != "hvh", "depth": mode != "hvh"}
        for key, label, choices in self.MENU_OPTIONS:
            text = dict(choices)[self.cfg[key]]
            b = self.menu_buttons[key]
            b["text"] = "%s:  %s" % (label, text)
            b["state"] = DGG.NORMAL if relevant[key] else DGG.DISABLED
            b["text_fg"] = CREAM if relevant[key] else (0.5, 0.55, 0.62, 1)
        if self.phase == "none":
            self.btn_resume.hide()
            self.btn_start.setPos(0, 0, -0.62)
        else:
            self.btn_resume.show()
            self.btn_start.setPos(-0.45, 0, -0.62)

    def toggle_menu(self):
        self.menu_open = not self.menu_open
        if self.phase == "none":
            self.menu_open = True
        if self.menu_open:
            self._refresh_menu()
            self.menu.show()
        else:
            self.menu.hide()
        self.hover_np.hide()
        for w in self.hud_widgets():
            (w.hide if self.menu_open else w.show)()
        if not self.menu_open and self.phase != "over":
            self.over_frame.hide()
        if self.phase == "over" and not self.menu_open:
            self.over_frame.show()

    def hud_widgets(self):
        ws = [self.banner, self.log_panel, self.hint, self.hover_text,
              self.btn_menu, self.btn_restart, self.btn_view]
        ws += [c["frame"] for c in self.cards]
        if self.phase != "over" or self.menu_open:
            ws.append(self.over_frame)
        return ws

    # ----------------------------------------------------------- HUD refresh
    def player_label(self, p):
        if self.cfg["mode"] == "hva":
            return "You" if self.ptype[p] == "human" else "AI"
        if self.cfg["mode"] == "ava":
            return "AI"
        return "Player %d" % (p + 1)

    def refresh_hud(self):
        ai_desc = "%s / %s / depth %d" % (
            {"alphabeta": "Alpha-Beta", "minimax": "Minimax"}[self.cfg["algo"]],
            {"heuristic1": "Heuristic 1", "heuristic2": "Heuristic 2"}[self.cfg["heur"]],
            self.cfg["depth"])
        cur = self.state[2] if (self.state and self.phase == "play") else None
        for p in (0, 1):
            card = self.cards[p]
            card["name"].setText("Player %d - %s" % (p + 1, PLAYER_NAMES[p]))
            if self.phase == "none":
                card["who"].setText("")
            else:
                card["who"].setText("Human" if self.ptype[p] == "human" else "AI: " + ai_desc)
            card["info"].setText(self.card_info[p])
            card["info"]["fg"] = WARN if self.card_info[p].startswith("!") else MUTED
            active = (cur == p) or (self.phase == "placement" and self.place_order[min(self.place_k, 3)] // 2 == p)
            card["frame"]["frameColor"] = (0.10, 0.20, 0.36, 0.92) if active else PANEL
        self.log_text.setText("\n".join(self.log_lines[-15:]))

    def set_status(self, a, b="", fg=CREAM):
        self.status_a.setText(a)
        self.status_a["fg"] = fg
        self.status_b.setText(b)

    def log(self, text):
        self.log_lines.append(text)
        self.refresh_hud()

    # --------------------------------------------------------------- camera
    def _place_camera(self):
        h, p = math.radians(self.cam_h), math.radians(self.cam_p)
        d = self.cam_d
        pos = self.cam_target + Vec3(math.sin(h) * math.cos(p), -math.cos(h) * math.cos(p), math.sin(p)) * d
        self.camera.setPos(pos)
        self.camera.lookAt(Point3(self.cam_target))

    def _zoom(self, direction):
        self.tgt_d = max(7.0, min(30.0, self.tgt_d + direction * 1.2))

    def _mouse_px(self):
        if self.mouseWatcherNode is None or not self.mouseWatcherNode.hasMouse():
            return None
        m = self.mouseWatcherNode.getMouse()
        w, h = self.win.getXSize(), self.win.getYSize()
        return m.getX() * w / 2, m.getY() * h / 2

    def _on_down(self, btn):
        px = self._mouse_px()
        if px:
            self.drag = {"btn": btn, "x": px[0], "y": px[1], "moved": 0.0}

    def _on_up(self, btn):
        d = self.drag
        if d and d["btn"] == btn:
            self.drag = None
            if btn == 1 and d["moved"] < 6:
                self._click()

    # ------------------------------------------------------------- picking
    def _pick(self):
        if self.mouseWatcherNode is None or not self.mouseWatcherNode.hasMouse():
            return None
        m = self.mouseWatcherNode.getMouse()
        self.ray.setFromLens(self.camNode, m.getX(), m.getY())
        self.trav.traverse(self.render)
        if self.queue.getNumEntries() == 0:
            return None
        self.queue.sortEntries()
        return int(self.queue.getEntry(0).getIntoNodePath().getTag("cell"))

    def _click(self):
        if self.menu_open or self.busy:
            return
        cell = self._pick()
        if cell is None:
            if self.stage in ("select_dest", "select_build"):
                self.undo_step()
            return
        self.on_cell_click(cell)

    # ---------------------------------------------------------- frame task
    def _frame(self, task):
        dt = min(globalClock.getDt(), 0.05)
        k = min(1.0, dt * 9)
        if self.drag:
            px = self._mouse_px()
            if px:
                dx, dy = px[0] - self.drag["x"], px[1] - self.drag["y"]
                self.drag["moved"] += abs(dx) + abs(dy)
                if self.drag["moved"] >= 6 or self.drag["btn"] == 3:
                    self.tgt_h -= dx * 0.30
                    self.tgt_p = max(14.0, min(88.0, self.tgt_p + dy * 0.25))
                    self.cam_h -= dx * 0.30
                    self.cam_p = max(14.0, min(88.0, self.cam_p + dy * 0.25))
                self.drag["x"], self.drag["y"] = px
        if self.menu_open or self.phase == "over":
            self.tgt_h += dt * 7
            self.cam_h += dt * 7
        self.cam_h += (self.tgt_h - self.cam_h) * k
        self.cam_p += (self.tgt_p - self.cam_p) * k
        self.cam_d += (self.tgt_d - self.cam_d) * k
        self._place_camera()

        # pulse highlights
        t = globalClock.getFrameTime()
        self.hl_root.setColorScale(1, 1, 1, 0.72 + 0.28 * math.sin(t * 5))

        # hover
        self.hover_cell = None
        if not self.menu_open and not (self.drag and self.drag["moved"] >= 6):
            self.hover_cell = self._pick()
        if self.hover_cell is not None and not self.busy:
            c = self.hover_cell
            self.hover_np.setPos(cell_xy(c)[0], cell_xy(c)[1], level_top(self.disp_level[c]) + 0.02)
            self.hover_np.show()
            lvl = self.disp_level[c]
            occ = [i for i, v in enumerate(self.view_cell) if v == c]
            what = "dome" if lvl >= 4 else ("level %d" % lvl if lvl else "ground")
            who = (" - %s worker" % PLAYER_NAMES[occ[0] // 2]) if occ else ""
            self.hover_text.setText("%s  %s%s" % (cell_name(c), what, who))
        else:
            self.hover_np.hide()
            self.hover_text.setText("")

        # animated "thinking..." dots
        if self.stage == "ai":
            dots = "." * (int(t * 2.5) % 4)
            self.status_a.setText("AI is thinking" + dots)
        return task.cont

    # ------------------------------------------------------------ highlights
    def set_highlights(self, items):
        for ch in self.hl_root.getChildren():
            ch.removeNode()
        for cell, kind in items:
            np_ = self.hl_proto.copyTo(self.hl_root)
            x, y = cell_xy(cell)
            np_.setPos(x, y, level_top(self.disp_level[cell]) + 0.015)
            r, g, b = HL_COLORS[kind]
            np_.setColorScale(r, g, b, 1)

    # ---------------------------------------------------- pieces & workers
    def _set_level(self, cell, level, animate):
        pieces = self.pieces[cell]
        while len(pieces) > level:
            pieces.pop().removeNode()
        while len(pieces) < level:
            i = len(pieces) + 1
            node = self.proto[i].copyTo(self.cell_roots[cell])
            z = (i - 1) * LEVEL_H if i <= 3 else 3 * LEVEL_H
            node.setZ(z)
            pieces.append(node)
            if animate:
                node.setZ(z + 2.4)
                LerpPosInterval(node, 0.42, Point3(0, 0, z), blendType="easeIn").start()
        self.disp_level[cell] = level
        self._update_collider(cell)

    def _worker_rest(self, cell):
        x, y = cell_xy(cell)
        return Point3(x, y, level_top(self.disp_level[cell]))

    def _spawn_worker(self, idx, cell, drop=True):
        node = self.pawn_proto[idx // 2].copyTo(self.render)
        self.blob_proto.copyTo(node).setZ(0.012)
        rest = self._worker_rest(cell)
        node.setPos(rest)
        if drop:
            node.setZ(rest.z + 2.2)
            LerpPosInterval(node, 0.45, rest, blendType="easeIn").start()
        self.worker_nodes[idx] = node
        self.view_cell[idx] = cell
        self._update_collider(cell)

    def _hop(self, idx, cell):
        node = self.worker_nodes[idx]
        old = self.view_cell[idx]
        p0 = node.getPos()
        p1 = self._worker_rest(cell)
        dur = 0.30 + 0.06 * (p1 - p0).length()

        def step(t, p0=p0, p1=p1, node=node):
            pos = p0 + (p1 - p0) * t
            pos.setZ(pos.getZ() + 0.55 * 4 * t * (1 - t))
            node.setPos(pos)

        self.view_cell[idx] = cell
        self._update_collider(old)
        self._update_collider(cell)
        return LerpFunc(step, fromData=0, toData=1, duration=dur, blendType="easeInOut")

    def _clear_board(self):
        for c in range(SIZE * SIZE):
            self._set_level(c, 0, False)
        for n in self.worker_nodes:
            if n:
                n.removeNode()
        self.worker_nodes = [None] * 4
        self.view_cell = [None] * 4
        for c in range(SIZE * SIZE):
            self._update_collider(c)
        if self.celebrate:
            self.celebrate.finish()
            self.celebrate = None
        self.set_highlights([])
        self.over_frame.hide()

    # -------------------------------------------------------------- game flow
    def start_game(self):
        self.token += 1
        for t in self.taskMgr.getTasksNamed("ai_poll") + self.taskMgr.getTasksNamed("ai_delay"):
            t.remove()
        mode = self.cfg["mode"]
        if mode == "hva":
            hs = self.cfg["human_side"]
            self.ptype = ["human" if p == hs else "ai" for p in (0, 1)]
        elif mode == "hvh":
            self.ptype = ["human", "human"]
        else:
            self.ptype = ["ai", "ai"]
        self._clear_board()
        self.state = None
        self.actions = []
        self.placed = [None] * 4
        self.place_k = 0
        self.sel_w = self.sel_dest = None
        self.winner = None
        self.busy = False
        self.move_no = 0
        self.log_lines = []
        self.card_info = ["", ""]
        self.phase = "placement"
        self.menu_open = False
        self.menu.hide()
        for w in self.hud_widgets():
            w.show()
        self.over_frame.hide()
        self.reset_camera()
        self.log("New game: %s" % {"hva": "Human vs AI", "hvh": "Human vs Human", "ava": "AI vs AI"}[mode])
        self.next_placement()

    def next_placement(self):
        if self.place_k >= 4:
            self.begin_play()
            return
        idx = self.place_order[self.place_k]
        p = idx // 2
        n = 1 if self.place_k < 2 else 2
        self.refresh_hud()
        if self.ptype[p] == "human":
            self.stage = "place"
            free = [c for c in range(SIZE * SIZE) if c not in self.placed]
            self.set_highlights([(c, "place") for c in free])
            self.set_status("%s: place worker %d of 2" % (self.player_label(p), n),
                            "Click any free tile - %s workers" % PLAYER_NAMES[p], GOLD)
        else:
            self.stage = "ai"
            self.set_highlights([])
            self.set_status("%s is placing a worker..." % self.player_label(p))
            tok = self.token
            self.taskMgr.doMethodLater(0.55, self._ai_place, "ai_delay", extraArgs=[tok], appendTask=True)

    def _ai_place(self, tok, task):
        if tok != self.token:
            return task.done
        free = [c for c in range(SIZE * SIZE) if c not in self.placed]
        inner = [c for c in free if 1 <= c // SIZE <= 3 and 1 <= c % SIZE <= 3]
        self.place_worker(random.choice(inner or free))
        return task.done

    def place_worker(self, cell):
        idx = self.place_order[self.place_k]
        self.placed[idx] = cell
        self._spawn_worker(idx, cell)
        self.log("P%d places on %s" % (idx // 2 + 1, cell_name(cell)))
        self.place_k += 1
        self.set_highlights([])
        self.busy = True
        Sequence(Wait(0.55), Func(self._placed_done)).start()

    def _placed_done(self):
        self.busy = False
        self.next_placement()

    def begin_play(self):
        # create_state(x, y, z, w) -> (board, workers, current_player)
        self.state = game_logic.create_state(*self.placed)
        self.phase = "play"
        self.log("Game on - Player 1 starts")
        self.begin_turn()

    def begin_turn(self):
        state = self.state
        winner = game_logic.get_winner(state)
        if winner is not None:
            self.end_game(winner, "climbed onto a level-3 tower")
            return
        self.actions = game_logic.get_actions(state)
        cp = state[2]
        if not self.actions:
            self.end_game(1 - cp, "%s has no legal move" % PLAYER_NAMES[cp])
            return
        self.refresh_hud()
        if self.ptype[cp] == "human":
            self.sel_w = self.sel_dest = None
            self.stage = "select_worker"
            self.show_stage()
        else:
            self.start_ai()

    def show_stage(self):
        cp = self.state[2]
        who = self.player_label(cp)
        workers = self.state[1]
        items = []
        if self.stage == "select_worker":
            movable = {a[0] for a in self.actions}
            items = [(workers[cp * 2 + i], "movable") for i in movable]
            self.set_status("%s: choose a worker" % who, "Click one of your %s workers" % PLAYER_NAMES[cp], GOLD)
        elif self.stage == "select_dest":
            items = [(workers[cp * 2 + self.sel_w], "select")]
            for dest in sorted({a[1] for a in self.actions if a[0] == self.sel_w}):
                win = any(a[0] == self.sel_w and a[1] == dest and a[2] is None for a in self.actions)
                items.append((dest, "win" if win else "dest"))
            self.set_status("%s: move" % who, "Green = move, gold = winning move", GOLD)
        elif self.stage == "select_build":
            items = [(self.sel_dest, "select")]
            for b in sorted({a[2] for a in self.actions if a[0] == self.sel_w and a[1] == self.sel_dest}):
                items.append((b, "build"))
            self.set_status("%s: build" % who, "Orange = build here. Backspace undoes the move", GOLD)
        self.set_highlights(items)

    def on_cell_click(self, cell):
        if self.stage == "place":
            if cell not in self.placed:
                self.place_worker(cell)
            return
        if self.phase != "play" or self.stage not in ("select_worker", "select_dest", "select_build"):
            return
        cp = self.state[2]
        workers = self.state[1]
        own = {workers[cp * 2 + i]: i for i in range(2)}

        if self.stage in ("select_worker", "select_dest"):
            if cell in own and any(a[0] == own[cell] for a in self.actions):
                self.sel_w = own[cell]
                self.stage = "select_dest"
                self.show_stage()
                return
            if self.stage == "select_dest":
                if cell in {a[1] for a in self.actions if a[0] == self.sel_w}:
                    if any(a[0] == self.sel_w and a[1] == cell and a[2] is None for a in self.actions):
                        self.make_move((self.sel_w, cell, None))
                        return
                    self.sel_dest = cell
                    self.stage = "select_build"
                    self.busy = True
                    Sequence(self._hop(cp * 2 + self.sel_w, cell), Func(self._preview_done)).start()
                    return
                self.sel_w = None
                self.stage = "select_worker"
                self.show_stage()
        elif self.stage == "select_build":
            if cell in {a[2] for a in self.actions if a[0] == self.sel_w and a[1] == self.sel_dest}:
                self.make_move((self.sel_w, self.sel_dest, cell))
            else:
                self.undo_step()

    def _preview_done(self):
        self.busy = False
        self.show_stage()

    def undo_step(self):
        if self.menu_open or self.busy or self.phase != "play":
            return
        if self.stage == "select_build":
            cp = self.state[2]
            idx = cp * 2 + self.sel_w
            start = self.state[1][idx]
            self.busy = True
            self.sel_dest = None
            self.stage = "select_dest"
            Sequence(self._hop(idx, start), Func(self._preview_done)).start()
        elif self.stage == "select_dest":
            self.sel_w = None
            self.stage = "select_worker"
            self.show_stage()

    def make_move(self, action):
        """Apply `action` using the project's own apply_action.

        NOTE: game_logic.apply_action only returns a state when the action
        includes a build. For a winning move (build_cell is None) it returns
        None, so the GUI builds the resulting state itself for display. The
        project code is left untouched.
        """
        state = self.state
        cp = state[2]
        idx = cp * 2 + action[0]
        start = state[1][idx]
        new_state = game_logic.apply_action(state, action)
        if new_state is None:
            board, workers, _ = state
            nw = list(workers)
            nw[idx] = action[1]
            new_state = (board, tuple(nw), 1 - cp)
        self.state = new_state
        self.busy = True
        self.set_highlights([])
        self.move_no += 1
        wi = action[0] + 1
        if action[2] is None:
            self.log("%d P%d W%d %s-%s WIN" % (self.move_no, cp + 1, wi, cell_name(start), cell_name(action[1])))
        else:
            self.log("%d P%d W%d %s-%s build %s" % (self.move_no, cp + 1, wi, cell_name(start),
                                                    cell_name(action[1]), cell_name(action[2])))
        steps = []
        if self.view_cell[idx] != action[1]:
            steps.append(self._hop(idx, action[1]))
        else:
            steps.append(Wait(0.05))
        if action[2] is not None:
            steps.append(Func(self._set_level, action[2], new_state[0][action[2]], True))
            steps.append(Wait(0.55))
        steps.append(Func(self._move_done))
        Sequence(*steps).start()

    def _move_done(self):
        self.busy = False
        if self.ptype[0] == "ai" and self.ptype[1] == "ai":
            self.taskMgr.doMethodLater(0.35, self._delayed_turn, "ai_delay",
                                       extraArgs=[self.token], appendTask=True)
        else:
            self.begin_turn()

    def _delayed_turn(self, tok, task):
        if tok == self.token:
            self.begin_turn()
        return task.done

    # ------------------------------------------------------------------ AI
    def start_ai(self):
        self.stage = "ai"
        self.set_highlights([])
        cp = self.state[2]
        self.set_status("AI is thinking", "%s - %s" % (PLAYER_NAMES[cp], self.cfg["algo"]), GOLD)
        box = {"done": False}
        args = (self.state, ALGORITHMS[self.cfg["algo"]], HEURISTICS[self.cfg["heur"]],
                self.cfg["depth"], box)
        threading.Thread(target=self.ai_thread, args=args, daemon=True).start()
        self.taskMgr.add(self._ai_poll, "ai_poll", extraArgs=[self.token, box, cp], appendTask=True)

    @staticmethod
    def ai_thread(state, algo, heuristic, depth, box):
        """Runs the project's choose_action(state, depth, heuristic) off the UI thread.

        alphabeta.choose_action returns (action, stats); minimax.choose_action
        returns just the action - both are handled. Any exception raised by
        the project code is captured and shown in the GUI.
        """
        t0 = time.time()
        try:
            out = algo.choose_action(state, depth, heuristic)
            stats = None
            if isinstance(out, tuple) and len(out) == 2 and isinstance(out[1], dict):
                out, stats = out
            box.update(ok=True, action=out, stats=stats)
        except Exception as e:  # noqa - report, don't crash the GUI
            tb = traceback.extract_tb(e.__traceback__)
            where = "%s:%d" % (os.path.basename(tb[-1].filename), tb[-1].lineno) if tb else "?"
            traceback.print_exc()
            box.update(ok=False, error="%s (%s)" % (type(e).__name__, where),
                       detail="%s: %s" % (type(e).__name__, e))
        box["time"] = time.time() - t0
        box["done"] = True

    def _ai_poll(self, tok, box, cp, task):
        if tok != self.token:
            return task.done
        if not box["done"]:
            return task.cont
        action, note = None, ""
        if box.get("ok") and box.get("action") in self.actions:
            action = box["action"]
            st = box.get("stats") or {}
            note = "%.1fs" % box["time"]
            if "nodes" in st:
                note += ", %d nodes" % st["nodes"]
            if "score" in st:
                note += ", score %s" % (round(st["score"], 1) if isinstance(st["score"], float) else st["score"])
            self.card_info[cp] = "Last move: " + note
        else:
            reason = box.get("error") or "returned no valid action"
            action = self.fallback_action()
            self.card_info[cp] = "! %s" % reason[:40]
            self.log("! %s: %s" % (self.cfg["algo"], reason.split(" ")[0]))
            self.log("  fallback move used")
            print("[GUI] the search failed (%s); a fallback move was played instead." % reason)
        self.make_move(action)
        return task.done

    def fallback_action(self):
        """Only used when the project's search raises an error: take a
        winning move if there is one, otherwise the best 1-ply move by the
        selected heuristic (random tie-break)."""
        for a in self.actions:
            if a[2] is None:
                return a
        heur = HEURISTICS[self.cfg["heur"]]
        cp = self.state[2]
        best, best_score = None, -1e18
        for a in self.actions:
            try:
                score = heur(game_logic.apply_action(self.state, a), cp)
            except Exception:
                score = 0
            score += random.random() * 1e-3
            if score > best_score:
                best, best_score = a, score
        return best or random.choice(self.actions)

    # ----------------------------------------------------------- game over
    def end_game(self, winner, reason):
        self.phase = "over"
        self.stage = None
        self.winner = winner
        self.busy = False
        self.winner_name = PLAYER_NAMES[winner]
        label = self.player_label(winner)
        wcells = [self.state[1][winner * 2 + i] for i in range(2)]
        wcells = [c for c in wcells if self.state[0][c] == 3] or wcells
        self.set_highlights([(c, "winner") for c in wcells[:1]])
        self.set_status("Game over", reason, GOLD)
        if self.cfg["mode"] == "hva":
            headline = "YOU WIN!" if self.ptype[winner] == "human" else "AI WINS"
        else:
            headline = "PLAYER %d WINS" % (winner + 1)
        self.over_a.setText(headline)
        self.over_a["fg"] = PLAYER_RGB[winner] + (1,) if sum(PLAYER_RGB[winner]) > 1.8 else GOLD
        self.over_b.setText("%s (%s) - %s" % (label, PLAYER_NAMES[winner], reason))
        self.over_frame.show()
        self.log("Winner: Player %d (%s)" % (winner + 1, PLAYER_NAMES[winner]))
        idx = winner * 2 + (0 if self.state[0][self.state[1][winner * 2]] == 3 else 1)
        node = self.worker_nodes[idx]
        if node:
            base = node.getPos()
            up = Point3(base.x, base.y, base.z + 0.5)
            self.celebrate = Sequence(
                LerpPosInterval(node, 0.28, up, blendType="easeOut"),
                LerpPosInterval(node, 0.28, base, blendType="easeIn"),
                Wait(0.08))
            self.celebrate.loop()
        self.refresh_hud()


def main():
    Game().run()


if __name__ == "__main__":
    main()
