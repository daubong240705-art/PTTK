"""Small PIL toolkit for UML-style report figures (use case, class, sequence, ERD, block).

All figures are black on white, drawn on a large canvas and cropped to their content.
Units are pixels; a figure about 1600 px wide is printed 16 cm wide in the report.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

FONT_DIRS = [Path(r"C:\Windows\Fonts"), Path("/Library/Fonts"), Path("/System/Library/Fonts/Supplemental"),
             Path("/usr/share/fonts/truetype/msttcorefonts"), Path("/usr/share/fonts/truetype/dejavu"),
             Path.home() / ".fonts"]
_FONTS = {
    (False, False): "arial.ttf",
    (True, False): "arialbd.ttf",
    (False, True): "ariali.ttf",
    (True, True): "arialbi.ttf",
}
# Dự phòng khi máy không có Arial (Linux): DejaVu có đủ dấu tiếng Việt
_FALLBACK = {(False, False): "DejaVuSans.ttf", (True, False): "DejaVuSans-Bold.ttf",
             (False, True): "DejaVuSans-Oblique.ttf", (True, True): "DejaVuSans-BoldOblique.ttf"}
_cache: dict = {}


def _find_font(names):
    for d in FONT_DIRS:
        for n in names:
            for cand in (n, n[:1].upper() + n[1:]):
                if (d / cand).exists():
                    return str(d / cand)
    raise FileNotFoundError(f"Không tìm thấy font {names}; cài Arial hoặc DejaVu, hoặc thêm thư mục vào FONT_DIRS trong uml.py")

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (225, 225, 225)
LIGHT = (243, 243, 243)
MID = (120, 120, 120)


def font(size: int, bold: bool = False, italic: bool = False, mono: bool = False):
    key = (size, bold, italic, mono)
    if key not in _cache:
        names = ["consola.ttf", "DejaVuSansMono.ttf"] if mono else [_FONTS[(bold, italic)], _FALLBACK[(bold, italic)]]
        _cache[key] = ImageFont.truetype(_find_font(names), size)
    return _cache[key]


class Canvas:
    def __init__(self, width: int = 2000, height: int = 1600):
        self.image = Image.new("RGB", (width, height), WHITE)
        self.d = ImageDraw.Draw(self.image)

    # ---------- text ----------
    def text_size(self, s: str, f) -> tuple[int, int]:
        box = self.d.textbbox((0, 0), s, font=f)
        return box[2] - box[0], box[3] - box[1]

    def wrap(self, s: str, f, max_w: int) -> list[str]:
        lines: list[str] = []
        for raw in s.split("\n"):
            cur = ""
            for word in raw.split():
                cand = word if not cur else cur + " " + word
                if self.text_size(cand, f)[0] <= max_w:
                    cur = cand
                else:
                    if cur:
                        lines.append(cur)
                    cur = word
            lines.append(cur)
        return lines

    def text(self, xy, s, size=28, bold=False, italic=False, anchor="la", fill=BLACK, mono=False):
        self.d.text(xy, s, font=font(size, bold, italic, mono), fill=fill, anchor=anchor)

    def text_block(self, box, s, size=28, bold=False, italic=False, spacing=6, align="center", valign="middle"):
        x1, y1, x2, y2 = box
        f = font(size, bold, italic)
        lines = self.wrap(s, f, max(10, x2 - x1 - 16))
        lh = size + spacing
        total = lh * len(lines) - spacing
        y = y1 + (y2 - y1 - total) / 2 if valign == "middle" else y1 + 8
        for line in lines:
            w = self.text_size(line, f)[0]
            if align == "center":
                x = x1 + (x2 - x1 - w) / 2
            else:
                x = x1 + 10
            self.d.text((x, y), line, font=f, fill=BLACK)
            y += lh
        return total

    def label(self, xy, s, size=24, anchor="mm", bg=True, italic=False, bold=False):
        """Text with a white background so it stays readable over lines."""
        f = font(size, bold, italic)
        lines = s.split("\n")
        widths = [self.text_size(t, f)[0] for t in lines]
        lh = size + 4
        w, h = max(widths), lh * len(lines)
        x, y = xy
        if anchor == "mm":
            x0, y0 = x - w / 2, y - h / 2
        elif anchor == "lm":
            x0, y0 = x, y - h / 2
        elif anchor == "rm":
            x0, y0 = x - w, y - h / 2
        elif anchor == "mb":
            x0, y0 = x - w / 2, y - h
        else:
            x0, y0 = x - w / 2, y
        if bg:
            self.d.rectangle((x0 - 5, y0 - 2, x0 + w + 5, y0 + h + 2), fill=WHITE)
        for i, t in enumerate(lines):
            tw = widths[i]
            self.d.text((x0 + (w - tw) / 2, y0 + i * lh), t, font=f, fill=BLACK)

    # ---------- shapes ----------
    def rect(self, box, width=3, fill=WHITE, radius=0, dashed=False):
        if dashed:
            x1, y1, x2, y2 = box
            if fill is not None:
                self.d.rectangle(box, fill=fill)
            self.line([(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)], width=width, dashed=True)
        elif radius:
            self.d.rounded_rectangle(box, radius=radius, outline=BLACK, width=width, fill=fill)
        else:
            self.d.rectangle(box, outline=BLACK, width=width, fill=fill)

    def line(self, pts, width=3, dashed=False, dash=14, gap=9, fill=BLACK):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if not dashed:
                self.d.line((x1, y1, x2, y2), fill=fill, width=width)
                continue
            length = math.hypot(x2 - x1, y2 - y1)
            if length == 0:
                continue
            ux, uy = (x2 - x1) / length, (y2 - y1) / length
            pos = 0.0
            while pos < length:
                end = min(pos + dash, length)
                self.d.line((x1 + ux * pos, y1 + uy * pos, x1 + ux * end, y1 + uy * end), fill=fill, width=width)
                pos += dash + gap

    def head(self, tail, tip, kind="open", size=22):
        """Arrow head at tip, pointing from tail to tip."""
        (sx, sy), (ex, ey) = tail, tip
        ang = math.atan2(ey - sy, ex - sx)
        ca, sa = math.cos(ang), math.sin(ang)

        def pt(back, side):
            return (ex - back * ca - side * sa, ey - back * sa + side * ca)

        if kind == "open":
            self.d.line((*pt(size, size * 0.55), ex, ey), fill=BLACK, width=3)
            self.d.line((*pt(size, -size * 0.55), ex, ey), fill=BLACK, width=3)
        elif kind == "filled":
            self.d.polygon([(ex, ey), pt(size, size * 0.5), pt(size, -size * 0.5)], fill=BLACK)
        elif kind == "triangle":
            self.d.polygon([(ex, ey), pt(size * 1.1, size * 0.6), pt(size * 1.1, -size * 0.6)], fill=WHITE, outline=BLACK)
            self.d.line([(ex, ey), pt(size * 1.1, size * 0.6), pt(size * 1.1, -size * 0.6), (ex, ey)], fill=BLACK, width=3)
        elif kind in ("diamond", "diamond_filled"):
            poly = [(ex, ey), pt(size * 0.9, size * 0.45), pt(size * 1.8, 0), pt(size * 0.9, -size * 0.45)]
            self.d.polygon(poly, fill=BLACK if kind == "diamond_filled" else WHITE)
            self.d.line(poly + [poly[0]], fill=BLACK, width=3)

    def arrow(self, pts, kind="open", dashed=False, width=3, start=None):
        self.line(pts, width=width, dashed=dashed)
        if kind:
            self.head(pts[-2], pts[-1], kind)
        if start:
            self.head(pts[1], pts[0], start)

    # ---------- output ----------
    def save(self, path: Path, margin: int = 24) -> Path:
        bg = Image.new("RGB", self.image.size, WHITE)
        bbox = ImageChops.difference(self.image, bg).getbbox()
        img = self.image
        if bbox:
            x1, y1, x2, y2 = bbox
            img = img.crop((max(0, x1 - margin), max(0, y1 - margin),
                            min(img.width, x2 + margin), min(img.height, y2 + margin)))
        path.parent.mkdir(parents=True, exist_ok=True)
        img.save(path, format="PNG", optimize=True)
        return path


# ---------------------------------------------------------------- anchors
def anchor(box, side: str, t: float = 0.5):
    x1, y1, x2, y2 = box
    if side == "top":
        return (x1 + (x2 - x1) * t, y1)
    if side == "bottom":
        return (x1 + (x2 - x1) * t, y2)
    if side == "left":
        return (x1, y1 + (y2 - y1) * t)
    if side == "right":
        return (x2, y1 + (y2 - y1) * t)
    raise ValueError(side)


# ---------------------------------------------------------------- class diagram
def class_box(c: Canvas, x, y, name, attrs=(), methods=(), stereo=None, width=None, size=24, title_size=27):
    """UML class with three compartments. Returns (x1, y1, x2, y2)."""
    f_member = font(size)
    f_title = font(title_size, bold=True)
    pad = 12
    lines_w = [c.text_size(m, f_member)[0] for m in list(attrs) + list(methods)]
    title_w = c.text_size(name, f_title)[0]
    w = width or max([title_w] + lines_w) + pad * 2 + 6
    lh = size + 7
    head_h = title_size + 22 + (size + 6 if stereo else 0)
    attr_h = max(1, len(attrs)) * lh + 10 if attrs else 16
    meth_h = len(methods) * lh + 10 if methods else 16
    h = head_h + attr_h + meth_h
    box = (x, y, x + w, y + h)
    c.d.rectangle(box, fill=WHITE, outline=BLACK, width=3)
    c.d.rectangle((x, y, x + w, y + head_h), fill=GRAY, outline=BLACK, width=3)
    ty = y + 10
    if stereo:
        c.text((x + w / 2, ty), f"«{stereo}»", size=size - 2, italic=True, anchor="mt")
        ty += size + 4
    c.text((x + w / 2, ty), name, size=title_size, bold=True, anchor="mt")
    yy = y + head_h + 6
    for a in attrs:
        c.text((x + pad, yy), a, size=size)
        yy += lh
    y2 = y + head_h + attr_h
    c.d.line((x, y2, x + w, y2), fill=BLACK, width=2)
    yy = y2 + 6
    for m in methods:
        c.text((x + pad, yy), m, size=size)
        yy += lh
    return box


# ---------------------------------------------------------------- use case
def actor(c: Canvas, cx, cy, name, size=26):
    """Stick figure; (cx, cy) is the head centre. Returns bounding box."""
    r = 20
    c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=BLACK, width=3)
    c.d.line((cx, cy + r, cx, cy + r + 55), fill=BLACK, width=3)
    c.d.line((cx - 34, cy + r + 18, cx + 34, cy + r + 18), fill=BLACK, width=3)
    c.d.line((cx, cy + r + 55, cx - 28, cy + r + 100), fill=BLACK, width=3)
    c.d.line((cx, cy + r + 55, cx + 28, cy + r + 100), fill=BLACK, width=3)
    lines = name.split("\n")
    for i, t in enumerate(lines):
        c.text((cx, cy + r + 112 + i * (size + 4)), t, size=size, bold=True, anchor="mt")
    return (cx - 40, cy - r, cx + 40, cy + r + 112 + len(lines) * (size + 4))


def usecase(c: Canvas, cx, cy, text, w=330, h=96, size=24, bold=False):
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    c.d.ellipse(box, outline=BLACK, width=3, fill=WHITE)
    c.text_block((box[0] + 18, box[1] + 4, box[2] - 18, box[3] - 4), text, size=size, bold=bold, spacing=3)
    return box


def ellipse_point(box, toward):
    """Point on an ellipse border in the direction of `toward`."""
    x1, y1, x2, y2 = box
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    a, b = (x2 - x1) / 2, (y2 - y1) / 2
    dx, dy = toward[0] - cx, toward[1] - cy
    if dx == 0 and dy == 0:
        return (cx, cy)
    t = 1 / math.sqrt((dx / a) ** 2 + (dy / b) ** 2)
    return (cx + dx * t, cy + dy * t)


def center(box):
    return ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)


def assoc(c: Canvas, actor_pt, uc_box):
    c.line([actor_pt, ellipse_point(uc_box, actor_pt)], width=3)


def uc_rel(c: Canvas, from_box, to_box, stereo="include", label_pos=0.5):
    a = ellipse_point(from_box, center(to_box))
    b = ellipse_point(to_box, center(from_box))
    c.arrow([a, b], kind="open", dashed=True)
    mx, my = a[0] + (b[0] - a[0]) * label_pos, a[1] + (b[1] - a[1]) * label_pos
    c.label((mx, my), f"«{stereo}»", size=21, italic=True)


def boundary(c: Canvas, box, title, size=28):
    c.rect(box, width=3, fill=None)
    c.text((box[0] + 18, box[1] + 12), title, size=size, bold=True)


# ---------------------------------------------------------------- sequence diagram
class Sequence:
    """Lifelines laid out left to right; messages advance a y cursor.

    Drawing is deferred: finish() paints lifelines, then activation bars, then messages,
    so labels and arrows always sit on top of the dashed lifelines.
    """

    def __init__(self, c: Canvas, parts, x0=60, gap=None, top=40, width=1800, head_size=24, step=74):
        self.c = c
        self.parts = parts
        n = len(parts)
        self.top = top
        self.step = step
        self.head_size = head_size
        gap = gap or (width - 2 * x0) / n
        self.xs = [x0 + gap * (i + 0.5) for i in range(n)]
        self.box_w = min(gap - 24, 300)
        self.ops: list = []
        self.bars: list = []
        self.open: dict[int, list] = {}
        self.frames: list = []
        self._draw_heads()

    def _draw_heads(self):
        c = self.c
        f = font(self.head_size, bold=True)
        max_lines = max(len(c.wrap(name, f, self.box_w - 16)) for name, _ in self.parts)
        h = 22 + max_lines * (self.head_size + 6)
        has_actor = any(k == "actor" for _, k in self.parts)
        self.head_h = max(h, 140 if has_actor else 0)
        for (name, kind), x in zip(self.parts, self.xs):
            if kind == "actor":
                r = 17
                cy = self.top + 18
                c.d.ellipse((x - r, cy - r, x + r, cy + r), outline=BLACK, width=3)
                c.d.line((x, cy + r, x, cy + r + 42), fill=BLACK, width=3)
                c.d.line((x - 26, cy + r + 14, x + 26, cy + r + 14), fill=BLACK, width=3)
                c.d.line((x, cy + r + 42, x - 22, cy + r + 76), fill=BLACK, width=3)
                c.d.line((x, cy + r + 42, x + 22, cy + r + 76), fill=BLACK, width=3)
                c.text((x, cy + r + 84), name, size=self.head_size, bold=True, anchor="mt")
            else:
                y1 = self.top + self.head_h - h
                box = (x - self.box_w / 2, y1, x + self.box_w / 2, y1 + h)
                c.d.rectangle(box, outline=BLACK, width=3, fill=GRAY)
                c.text_block(box, name, size=self.head_size, bold=True, spacing=4)
        self.y = self.top + self.head_h + 60
        self.last_y = self.y - 30

    # activation bars ------------------------------------------------------
    def activate(self, i):
        self.open.setdefault(i, []).append(self.last_y)

    def deactivate(self, i):
        start = self.open[i].pop()
        self.bars.append((i, start, self.last_y + 14, len(self.open[i])))

    def _edge(self, i, toward_right):
        depth = len(self.open.get(i, []))
        off = 9 + 8 * max(0, depth - 1) if depth else 0
        return self.xs[i] + (off if toward_right else -off)

    # messages ---------------------------------------------------------------
    def msg(self, i, j, text, kind="sync", size=24, step=None):
        y = self.y
        right = j > i
        x1 = self._edge(i, right)
        x2 = self._edge(j, not right)
        lines = text.split("\n")
        self.last_y = y

        def op(c=self.c):
            c.arrow([(x1, y), (x2, y)], kind="filled" if kind == "sync" else "open", dashed=kind == "return")
            for k, t in enumerate(reversed(lines)):
                c.label(((x1 + x2) / 2, y - 18 - k * (size + 4)), t, size=size, bg=True)

        self.ops.append(op)
        self.y += (step or self.step) + (len(lines) - 1) * (size + 4)

    def self_msg(self, i, text, size=24, step=None):
        x = self._edge(i, True)
        y = self.y - 14
        lines = text.split("\n")
        self.last_y = y + 30

        def op(c=self.c):
            c.arrow([(x, y), (x + 50, y), (x + 50, y + 30), (x + 4, y + 30)], kind="filled")
            for k, t in enumerate(lines):
                c.label((x + 62, y + 15 - (len(lines) - 1) * (size + 4) / 2 + k * (size + 4)), t, size=size, anchor="lm")

        self.ops.append(op)
        self.y += (step or self.step) + 10 + (len(lines) - 1) * (size + 4)

    # combined fragments -----------------------------------------------------
    def frame_start(self, kind, cond, i_from, i_to):
        self.frames.append([kind, cond, i_from, i_to, self.y - 36, []])
        self.y += 40

    def frame_else(self, cond):
        self.frames[-1][5].append((self.y - 34, cond))
        self.y += 40

    def frame_end(self):
        kind, cond, i, j, y1, elses = self.frames.pop()
        x1 = self.xs[i] - self.box_w / 2 + 4
        x2 = self.xs[j] + self.box_w / 2 - 4
        y2 = self.y - 36

        def op(c=self.c):
            c.rect((x1, y1, x2, y2), width=2, fill=None)
            tw = c.text_size(kind, font(22, bold=True))[0] + 26
            c.d.polygon([(x1, y1), (x1 + tw, y1), (x1 + tw, y1 + 22), (x1 + tw - 10, y1 + 32), (x1, y1 + 32)], fill=WHITE, outline=BLACK)
            c.text((x1 + 8, y1 + 4), kind, size=22, bold=True)
            c.label((x1 + tw + 10, y1 + 16), f"[{cond}]", size=23, anchor="lm", italic=True)
            for ey, econd in elses:
                c.line([(x1, ey), (x2, ey)], width=2, dashed=True)
                c.label((x1 + 12, ey + 17), f"[{econd}]", size=23, anchor="lm", italic=True)

        self.ops.append(op)
        self.y += 14

    def note(self, i, text, width=440, size=21, j=None):
        x = self.xs[i] if j is None else (self.xs[i] + self.xs[j]) / 2
        f = font(size, italic=True)
        lines = self.c.wrap(text, f, width - 24)
        h = len(lines) * (size + 5) + 16
        y0 = self.y - 30

        def op(c=self.c):
            box = (x - width / 2, y0, x + width / 2, y0 + h)
            c.d.rectangle(box, fill=LIGHT, outline=BLACK, width=2)
            for k, t in enumerate(lines):
                c.text((box[0] + 12, box[1] + 8 + k * (size + 5)), t, size=size, italic=True)

        self.ops.append(op)
        self.y += h + 30

    def finish(self, extra=10):
        c = self.c
        bottom = self.y + extra - 30
        for x in self.xs:
            c.line([(x, self.top + self.head_h), (x, bottom)], width=2, dashed=True, dash=10, gap=8)
        for i, y1, y2, depth in sorted(self.bars, key=lambda b: b[3]):
            off = 8 * depth
            c.d.rectangle((self.xs[i] - 9 + off, y1, self.xs[i] + 9 + off, y2), fill=WHITE, outline=BLACK, width=2)
        for op in self.ops:
            op()
        return bottom


# ---------------------------------------------------------------- ERD
def entity(c: Canvas, x, y, title, columns, width=None, size=23, subtitle=None, dashed=False):
    """Entity box; columns are (key, name, type). key in {'PK','FK','PK,FK','UQ',''}."""
    f = font(size)
    fb = font(size, bold=True)
    key_w = max([60] + [c.text_size(k, font(size - 3, bold=True))[0] + 22 for k, n, t in columns])
    name_w = max(c.text_size(n, fb if k.startswith("PK") else f)[0] for k, n, t in columns) + 24
    type_w = max(c.text_size(t, f)[0] for k, n, t in columns) + 24
    title_w = c.text_size(title, font(size + 3, bold=True))[0] + 30
    w = width or max(key_w + name_w + type_w, title_w)
    lh = size + 12
    head = size + 26 + (size + 2 if subtitle else 0)
    h = head + lh * len(columns) + 8
    box = (x, y, x + w, y + h)
    c.d.rectangle(box, fill=WHITE)
    c.d.rectangle((x, y, x + w, y + head), fill=GRAY)
    c.rect(box, width=3, fill=None, dashed=dashed)
    c.line([(x, y + head), (x + w, y + head)], width=2, dashed=dashed)
    c.text((x + w / 2, y + 10), title, size=size + 3, bold=True, anchor="mt")
    if subtitle:
        c.text((x + w / 2, y + 14 + size + 3), subtitle, size=size - 3, italic=True, anchor="mt")
    yy = y + head + 6
    for k, n, t in columns:
        c.text((x + 10, yy), k, size=size - 3, bold=True)
        c.text((x + key_w, yy), n, size=size, bold=k.startswith("PK"))
        c.text((x + w - 12, yy), t, size=size - 2, anchor="ra")
        yy += lh
    return box


def crow(c: Canvas, pt, direction, kind):
    """Crow's foot end marker at pt; direction is the unit vector pointing out of the entity."""
    x, y = pt
    dx, dy = direction
    px, py = -dy, dx  # perpendicular
    if kind in ("many", "zero_many", "one_many"):
        tip = (x + dx * 30, y + dy * 30)
        for s in (-16, 0, 16):
            c.d.line((tip[0], tip[1], x + px * s, y + py * s), fill=BLACK, width=3)
        bar = (x + dx * 42, y + dy * 42)
        if kind == "one_many":
            c.d.line((bar[0] - px * 15, bar[1] - py * 15, bar[0] + px * 15, bar[1] + py * 15), fill=BLACK, width=3)
        if kind == "zero_many":
            r = 9
            cx, cy = x + dx * 48, y + dy * 48
            c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=BLACK, width=3, fill=WHITE)
    else:  # one / zero_one
        for dist in (14, 26):
            if kind == "zero_one" and dist == 26:
                r = 9
                cx, cy = x + dx * 32, y + dy * 32
                c.d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=BLACK, width=3, fill=WHITE)
                continue
            bx, by = x + dx * dist, y + dy * dist
            c.d.line((bx - px * 15, by - py * 15, bx + px * 15, by + py * 15), fill=BLACK, width=3)


def relation(c: Canvas, pts, end_a, end_b, label=None, label_at=None, dashed=False):
    c.line(pts, width=3, dashed=dashed)
    (ax, ay), (bx, by) = pts[0], pts[1]
    la = math.hypot(bx - ax, by - ay) or 1
    crow(c, pts[0], ((bx - ax) / la, (by - ay) / la), end_a)
    (cx, cy), (dx, dy) = pts[-1], pts[-2]
    lb = math.hypot(dx - cx, dy - cy) or 1
    crow(c, pts[-1], ((dx - cx) / lb, (dy - cy) / lb), end_b)
    if label:
        if label_at is None:
            (sx, sy), (ex, ey) = pts[len(pts) // 2 - 1], pts[len(pts) // 2]
            label_at = ((sx + ex) / 2, (sy + ey) / 2)
        c.label(label_at, label, size=21, italic=True)


# ---------------------------------------------------------------- block diagrams
def block(c: Canvas, box, title, size=26, bold=True, fill=WHITE, radius=14, width=3, dashed=False):
    if dashed:
        c.rect(box, width=width, fill=fill, dashed=True)
    else:
        c.rect(box, width=width, fill=fill, radius=radius)
    c.text_block(box, title, size=size, bold=bold, spacing=4)
    return box


def group(c: Canvas, box, title, size=28, fill=None, dashed=False):
    c.rect(box, width=3, fill=fill, radius=0 if dashed else 18, dashed=dashed)
    tw, th = c.text_size(title, font(size, bold=True))
    c.d.rectangle((box[0] + 20, box[1] - th / 2 - 8, box[0] + 40 + tw, box[1] + th / 2 + 10), fill=WHITE)
    c.text((box[0] + 30, box[1] - th / 2 - 4), title, size=size, bold=True)
    return box


# ---------------------------------------------------------------- class relations
def edge(c: Canvas, a, a_side, b, b_side, kind="assoc", label=None, ta=0.5, tb=0.5,
         via=None, mult_a=None, mult_b=None, label_off=(0, -20)):
    """Orthogonal connector between two boxes.

    kind: assoc (open arrow), dep (dashed open arrow), comp (filled diamond at a),
    agg (hollow diamond at a), real (dashed hollow triangle at b), gen (hollow triangle at b), line.
    """
    s = anchor(a, a_side, ta)
    e = anchor(b, b_side, tb)
    if via is not None:
        pts = [s, *via, e]
    elif a_side in ("top", "bottom") and b_side in ("top", "bottom"):
        if abs(s[0] - e[0]) < 2:
            pts = [s, e]
        else:
            my = (s[1] + e[1]) / 2
            pts = [s, (s[0], my), (e[0], my), e]
    elif a_side in ("left", "right") and b_side in ("left", "right"):
        if abs(s[1] - e[1]) < 2:
            pts = [s, e]
        else:
            mx = (s[0] + e[0]) / 2
            pts = [s, (mx, s[1]), (mx, e[1]), e]
    elif a_side in ("left", "right"):
        pts = [s, (e[0], s[1]), e]
    else:
        pts = [s, (s[0], e[1]), e]
    dashed = kind in ("dep", "real")
    c.line(pts, width=3, dashed=dashed)
    if kind in ("assoc", "dep"):
        c.head(pts[-2], pts[-1], "open")
    elif kind in ("real", "gen"):
        c.head(pts[-2], pts[-1], "triangle")
    elif kind == "comp":
        c.head(pts[1], pts[0], "diamond_filled")
    elif kind == "agg":
        c.head(pts[1], pts[0], "diamond")
    if label:
        k = len(pts) // 2
        (x1, y1), (x2, y2) = pts[k - 1], pts[k]
        c.label(((x1 + x2) / 2 + label_off[0], (y1 + y2) / 2 + label_off[1]), label, size=22, italic=True)
    for m, p, q in ((mult_a, pts[0], pts[1]), (mult_b, pts[-1], pts[-2])):
        if m:
            dx, dy = q[0] - p[0], q[1] - p[1]
            n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
            ux, uy = dx / n, dy / n
            c.label((p[0] + ux * 30 - uy * 22, p[1] + uy * 30 + ux * 22), m, size=22, bg=False)
    return pts
