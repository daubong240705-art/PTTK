"""Layout helpers on top of uml.py: class grid, use case column, entity shortcut."""
from __future__ import annotations

from uml import Canvas, class_box, entity, usecase


class Grid:
    """Places class boxes row by row on fixed columns and remembers them by key.

    g = Grid(c, col_x=[20, 620, 1220], col_w=[500, 500, 500])
    g.row([(0, "key", "ClassName", ["- field: Type"], ["+ method()"], None), ...])
    g["key"] -> (x1, y1, x2, y2)
    """

    def __init__(self, c: Canvas, col_x: list[int], col_w: list[int], top=20, gap=95):
        self.c = c
        self.col_x = col_x
        self.col_w = col_w
        self.y = top
        self.gap = gap
        self.boxes: dict[str, tuple] = {}

    def row(self, cells, gap=None):
        """cells: list of (col, key, name, attrs, methods, stereo)."""
        bottom = self.y
        for col, key, name, attrs, methods, stereo in cells:
            box = class_box(self.c, self.col_x[col], self.y, name, attrs, methods, stereo=stereo, width=self.col_w[col])
            self.boxes[key] = box
            bottom = max(bottom, box[3])
        self.y = bottom + (gap or self.gap)
        return bottom

    def __getitem__(self, key):
        return self.boxes[key]


def ent(c, x, y, title, cols, subtitle=None, dashed=False, width=None):
    """Entity table; cols = [(key, name, type)], key in {'PK','FK','PK,FK','UQ',''}. dashed=True for in-memory objects."""
    return entity(c, x, y, title, cols, subtitle=subtitle, dashed=dashed, width=width)


def uc_column(c, items, actor_pts, base_x, w=430, h=100, arc=40, size=25):
    """Use cases laid out in an arc facing their actor; association lines drawn first so they sit behind.

    items: list of (key, y, text, actor_index or None). actor_pts: list of (x, y) line start points.
    actor_index None = use case without an actor line (e.g. target of include/extend).
    """
    boxes = {}
    for key, y, text, ai in items:
        cx = base_x if ai is None else base_x + arc * (abs(y - actor_pts[ai][1]) / 100) ** 1.2
        boxes[key] = (cx - w / 2, y - h / 2, cx + w / 2, y + h / 2)
    for key, y, text, ai in items:
        if ai is not None:
            c.line([actor_pts[ai], (boxes[key][0], y)], width=3)
    for key, y, text, ai in items:
        box = boxes[key]
        usecase(c, (box[0] + box[2]) / 2, y, text, w=w, h=h, size=size)
    return boxes
