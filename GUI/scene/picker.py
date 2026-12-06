"""Mouse picking: finds which board cell is under the mouse."""

from panda3d.core import (CollisionTraverser, CollisionHandlerQueue, CollisionNode,
                          CollisionRay, CollisionBox, BitMask32, Point3)

from GUI.settings import SIZE
from GUI.helpers import level_top

PICK_MASK = BitMask32.bit(1)


class Picker:
    def __init__(self, base, board):
        self.base = base
        self.board = board
        self.traverser = CollisionTraverser()
        self.queue = CollisionHandlerQueue()
        self._make_ray()
        self.cell_colliders = [self._make_cell_collider(c) for c in range(SIZE * SIZE)]
        for cell in range(SIZE * SIZE):
            self.refresh(cell)

    def _make_ray(self):
        node = CollisionNode("mouse_ray")
        node.setFromCollideMask(PICK_MASK)
        node.setIntoCollideMask(BitMask32.allOff())
        self.ray = CollisionRay()
        node.addSolid(self.ray)
        self.traverser.addCollider(self.base.camera.attachNewNode(node), self.queue)

    def _make_cell_collider(self, cell):
        node = CollisionNode("cellcol")
        node.setIntoCollideMask(PICK_MASK)
        node.setFromCollideMask(BitMask32.allOff())
        path = self.board.cell_roots[cell].attachNewNode(node)
        path.setTag("cell", str(cell))
        return path

    def refresh(self, cell):
        """Resize a cell's click box (taller when it has a tower or worker)."""
        level = self.board.disp_level[cell]
        height = level_top(level)
        if self.board.has_worker(cell):
            height += 0.8
        if level >= 4:
            height += 0.45
        height = max(0.25, height)
        node = self.cell_colliders[cell].node()
        node.clearSolids()
        node.addSolid(CollisionBox(Point3(0, 0, height / 2 - 0.08), 0.48, 0.48, height / 2))

    def pick(self):
        """Cell number under the mouse, or None."""
        watcher = self.base.mouseWatcherNode
        if watcher is None or not watcher.hasMouse():
            return None
        mouse = watcher.getMouse()
        self.ray.setFromLens(self.base.camNode, mouse.getX(), mouse.getY())
        self.traverser.traverse(self.base.render)
        if self.queue.getNumEntries() == 0:
            return None
        self.queue.sortEntries()
        return int(self.queue.getEntry(0).getIntoNodePath().getTag("cell"))
