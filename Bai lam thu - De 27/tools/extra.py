"""Helpers bổ sung: biểu đồ giao tiếp, gói, triển khai."""
from __future__ import annotations

import math

from uml import BLACK, GRAY, LIGHT, WHITE, Canvas, font


def rect_point(box, toward):
    """Giao điểm của tia từ tâm box hướng tới `toward` với viền box."""
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = toward[0] - cx, toward[1] - cy
    if dx == 0 and dy == 0:
        return (cx, cy)
    sx = (x2 - x1) / 2 / abs(dx) if dx else 1e9
    sy = (y2 - y1) / 2 / abs(dy) if dy else 1e9
    s = min(sx, sy)
    return (cx + dx * s, cy + dy * s)


def ctr(box):
    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)


def obj(c: Canvas, cx, cy, name, size=24, w=None, h=64):
    """Đối tượng trong biểu đồ giao tiếp: ô xám, tên gạch chân."""
    f = font(size, bold=True)
    tw = c.text_size(name, f)[0]
    w = w or tw + 40
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    c.d.rectangle(box, fill=GRAY, outline=BLACK, width=3)
    c.text((cx, cy), name, size=size, bold=True, anchor="mm")
    c.d.line((cx - tw / 2, cy + size / 2 + 3, cx + tw / 2, cy + size / 2 + 3), fill=BLACK, width=2)
    return box


def actor_c(c: Canvas, cx, cy, name, size=24):
    """Tác nhân nhỏ; trả về box bao để nối đường."""
    r = 18
    c.d.ellipse((cx - r, cy - 60 - r, cx + r, cy - 60 + r), outline=BLACK, width=3)
    c.d.line((cx, cy - 42, cx, cy + 8), fill=BLACK, width=3)
    c.d.line((cx - 30, cy - 26, cx + 30, cy - 26), fill=BLACK, width=3)
    c.d.line((cx, cy + 8, cx - 26, cy + 48), fill=BLACK, width=3)
    c.d.line((cx, cy + 8, cx + 26, cy + 48), fill=BLACK, width=3)
    lines = name.split("\n")
    for i, t in enumerate(lines):
        c.text((cx, cy + 56 + i * (size + 4)), t, size=size, bold=True, anchor="mt")
    return (cx - 34, cy - 80, cx + 34, cy + 50)


ARROWS = {"r": "→", "l": "←", "u": "↑", "d": "↓"}


def _dir(p, q, horizontal_bias=0.6):
    dx, dy = q[0] - p[0], q[1] - p[1]
    if abs(dx) >= abs(dy) * horizontal_bias:
        return "r" if dx > 0 else "l"
    return "d" if dy > 0 else "u"


def link(c: Canvas, a, b, via=None):
    """Vẽ liên kết giữa hai box (thẳng hoặc gấp khúc). Trả về danh sách điểm."""
    if via:
        pts = [rect_point(a, via[0]), *via, rect_point(b, via[-1])]
    else:
        pts = [rect_point(a, ctr(b)), rect_point(b, ctr(a))]
    c.line(pts, width=3)
    return pts


def msgs(c: Canvas, pts, items, seg=0, t=0.5, off=(0, -30), size=22, anchor="mm"):
    """Ghi các thông điệp cạnh một đoạn của liên kết.

    items: list of (text, forward) — forward=True nghĩa là gửi theo chiều pts[0] -> pts[-1].
    Mũi tên được chọn theo hướng của đoạn `seg`.
    """
    p, q = pts[seg], pts[seg + 1]
    fwd = _dir(p, q)
    back = {"r": "l", "l": "r", "u": "d", "d": "u"}[fwd]
    lines = []
    for text, forward in items:
        ar = ARROWS[fwd if forward else back]
        lines.append(f"{text} {ar}" if ar in "→↓" else f"{ar} {text}")
    mx, my = p[0] + (q[0] - p[0]) * t + off[0], p[1] + (q[1] - p[1]) * t + off[1]
    c.label((mx, my), "\n".join(lines), size=size, anchor=anchor)


# ------------------------------------------------------------------ package diagram
def package(c: Canvas, box, name, items=(), size=26, item_size=22, fill=WHITE, cols=1, stereo=None):
    x1, y1, x2, y2 = box
    f = font(size, bold=True)
    tw = c.text_size(name, f)[0]
    tab_w, tab_h = tw + 36, size + 18
    c.d.rectangle((x1, y1 - tab_h, x1 + tab_w, y1), fill=GRAY, outline=BLACK, width=3)
    c.text((x1 + 18, y1 - tab_h + 8), name, size=size, bold=True)
    c.d.rectangle(box, fill=fill, outline=BLACK, width=3)
    yy = y1 + 14
    if stereo:
        c.text(((x1 + x2) / 2, yy), f"«{stereo}»", size=item_size, italic=True, anchor="mt")
        yy += item_size + 12
    if items:
        per = math.ceil(len(items) / cols)
        cw = (x2 - x1 - 20) / cols
        for k, it in enumerate(items):
            col, row = divmod(k, per)
            c.text((x1 + 22 + col * cw, yy + row * (item_size + 10)), it, size=item_size)
    return box


# ------------------------------------------------------------------ deployment diagram
def node(c: Canvas, box, title, stereo=None, depth=26, size=26, fill=WHITE):
    x1, y1, x2, y2 = box
    top = [(x1, y1), (x1 + depth, y1 - depth), (x2 + depth, y1 - depth), (x2, y1)]
    side = [(x2, y1), (x2 + depth, y1 - depth), (x2 + depth, y2 - depth), (x2, y2)]
    c.d.polygon(top, fill=GRAY, outline=BLACK)
    c.d.line(top + [top[0]], fill=BLACK, width=3)
    c.d.polygon(side, fill=GRAY, outline=BLACK)
    c.d.line(side + [side[0]], fill=BLACK, width=3)
    c.d.rectangle(box, fill=fill, outline=BLACK, width=3)
    yy = y1 + 10
    if stereo:
        c.text(((x1 + x2) / 2, yy), f"«{stereo}»", size=size - 4, italic=True, anchor="mt")
        yy += size + 2
    c.text(((x1 + x2) / 2, yy), title, size=size, bold=True, anchor="mt")
    return box


def component(c: Canvas, box, name, stereo="component", size=22, fill=LIGHT):
    x1, y1, x2, y2 = box
    c.d.rectangle(box, fill=fill, outline=BLACK, width=2)
    # biểu tượng component nhỏ góc phải
    ix, iy = x2 - 34, y1 + 10
    c.d.rectangle((ix, iy, ix + 22, iy + 26), fill=WHITE, outline=BLACK, width=2)
    c.d.rectangle((ix - 6, iy + 5, ix + 6, iy + 10), fill=WHITE, outline=BLACK, width=2)
    c.d.rectangle((ix - 6, iy + 15, ix + 6, iy + 20), fill=WHITE, outline=BLACK, width=2)
    lines = [f"«{stereo}»"] + name.split("\n")
    lh = size + 6
    y = (y1 + y2) / 2 - lh * len(lines) / 2
    for i, t in enumerate(lines):
        c.text(((x1 + x2) / 2 - 12, y + i * lh), t, size=size, italic=(i == 0), bold=(i > 0), anchor="mt")
    return box
