"""Thư viện vẽ hình dùng chung cho bài thi PTTK HTTT (bản rút gọn: Câu 1, 2, 3, 5).

Mỗi đề chỉ khai báo dữ liệu (lớp, form, DAO, thông điệp) rồi gọi các hàm dưới đây.
"""
from __future__ import annotations

import itertools
import math
import re
from pathlib import Path

from extra import actor_c, component, link, msgs, node, obj, package, rect_point
from uml import LIGHT, Canvas, actor, anchor, block, boundary, class_box, edge, font, group, uc_rel, usecase

AP = "+actionPerformed(e: ActionEvent)"


def mult(c, pts, ma, mb):
    for m, p, q in ((ma, pts[0], pts[1]), (mb, pts[-1], pts[-2])):
        if not m:
            continue
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / n, dy / n
        c.label((p[0] + ux * 28 - uy * 24, p[1] + uy * 28 + ux * 24), m, size=24, bg=False, bold=True)


def mid(b):
    return (b[1] + b[3]) / 2


def cx(b):
    return (b[0] + b[2]) / 2


# =========================================================================== 1a. use case
def usecase_diagram(path, system, actors, mains, subs=(), extends=()):
    """actors: [(key, name, y)]; mains: [(key, text, actor_key, y)] cột giữa;
    subs: [(key, text, parent_key, y[, "extend"])] cột phải («include» mặc định; "extend": mũi tên về parent); extends: [(key, text, target_key)] cạnh use case đích."""
    W, H = 380, 104
    ys = [a[2] for a in actors] + [m[3] for m in mains] + [s[3] for s in subs]
    bottom = max(ys) + 110
    c = Canvas(1760, bottom + 60)
    boundary(c, (300, 20, 1730, bottom), f"Hệ thống {system}")
    A = {}
    for k, name, y in actors:
        actor(c, 130, y, name)
        A[k] = (175, y + 50)
    pos = {}
    for k, text, ak, y in mains:
        pos[k] = (560, y, text, True)
        c.line([A[ak], (560 - W / 2 + 4, y)], width=3)
    for k, text, pk, y, *_ in subs:
        pos[k] = (1080, y, text, False)
    B = {}
    for k, (x, y, text, bold) in pos.items():
        B[k] = usecase(c, x, y, text, w=W, h=H, size=25, bold=bold)
    for k, text, tk in extends:
        B[k] = usecase(c, 1500, mid(B[tk]), text, w=330, h=H, size=25)
    for k, text, pk, y, *kind in subs:
        for p in (pk if isinstance(pk, tuple) else (pk,)):
            if kind and kind[0] == "extend":
                uc_rel(c, B[k], B[p], "extend", 0.42)
            else:
                uc_rel(c, B[p], B[k], "include", 0.58)
    for k, text, tk in extends:
        uc_rel(c, B[k], B[tk], "extend", 0.5)
    return c.save(path)


# =========================================================================== 2b. lớp phân tích
def class_grid(path, classes, rels, colx=(20, 640, 1260), w=440, row_gap=130):
    """classes: [(key, row, col, Name, attrs)]; rels: [(a, b, ma, mb, opts?)].

    opts: kind ('line' | 'agg' | 'gen'), dx, dy (lệch đường), via (điểm gấp),
    sides=(cạnh_a, cạnh_b) + ta, tb (0..1) + mx/my: đi dây vuông góc theo cạnh.
    """
    c = Canvas(1760, 2400)
    B, y = {}, 20
    rows = sorted({r for _, r, *_ in classes})
    for r in rows:
        bottom = y
        for key, rr, col, name, attrs in classes:
            if rr == r:
                B[key] = class_box(c, colx[col], y, name, attrs, (), width=w)
                bottom = max(bottom, B[key][3])
        y = bottom + row_gap
    info = {k: (r, col) for k, r, col, *_ in classes}
    for rel in rels:
        a, b, ma, mb = rel[:4]
        o = rel[4] if len(rel) > 4 else {}
        A, Bb = B[a], B[b]
        (ra, ca), (rb, cb) = info[a], info[b]
        if "sides" in o:
            sa, sb = o["sides"]
            p, q = anchor(A, sa, o.get("ta", 0.5)), anchor(Bb, sb, o.get("tb", 0.5))
            if sa in ("left", "right") and sb in ("left", "right"):
                mx = o.get("mx", (p[0] + q[0]) / 2)
                pts = [p, (mx, p[1]), (mx, q[1]), q]
            elif sa in ("top", "bottom") and sb in ("top", "bottom"):
                my = o.get("my", (p[1] + q[1]) / 2)
                pts = [p, (p[0], my), (q[0], my), q]
            elif sa in ("left", "right"):
                pts = [p, (q[0], p[1]), q]
            else:
                pts = [p, (p[0], q[1]), q]
        elif "via" in o:
            pts = [rect_point(A, o["via"][0]), *o["via"], rect_point(Bb, o["via"][-1])]
        elif ra == rb:
            yy = (max(A[1], Bb[1]) + min(A[3], Bb[3])) / 2 + o.get("dy", 0)
            pts = [(A[2], yy), (Bb[0], yy)] if ca < cb else [(A[0], yy), (Bb[2], yy)]
        elif ca == cb:
            xx = cx(A) + o.get("dx", 0)
            pts = [(xx, A[3]), (xx, Bb[1])] if ra < rb else [(xx, A[1]), (xx, Bb[3])]
        else:
            pts = [rect_point(A, (cx(Bb), mid(Bb))), rect_point(Bb, (cx(A), mid(A)))]
        c.line(pts, width=3)
        kind = o.get("kind", "line")
        if kind == "agg":
            c.head(pts[1], pts[0], "diamond")
        elif kind == "gen":
            c.head(pts[-2], pts[-1], "triangle")
        mult(c, pts, ma, mb)
    return c.save(path)


# =========================================================================== 3a. giao tiếp
def _arrowed(items, fwd_dir):
    back = {"r": "l", "l": "r", "u": "d", "d": "u"}[fwd_dir]
    ar = {"r": "→", "l": "←", "u": "↑", "d": "↓"}
    out = []
    for text, forward in items:
        a = ar[fwd_dir if forward else back]
        out.append(f"{text} {a}" if a in "→↓" else f"{a} {text}")
    return "\n".join(out)


def _nlines(items):
    return sum(t.count("\n") + 1 for t, _ in items)


def comm(path, title, actor_name, forms, daos, amsgs, fmsgs, dmsgs, note=None, actor_y=None, fx=800, dx=1480):
    """forms: [(key, name, y)] cột x=fx; daos: [(key, name, y)] cột x=dx.
    amsgs: {form_key: [(text, forward)]}; fmsgs: [(a, b, items)]; dmsgs: [(form, dao, items)]."""
    ymax = max([y for *_, y in forms] + [y for *_, y in daos])
    c = Canvas(1760, ymax + 200)
    c.text((20, 10), f"sd {title}", size=26, bold=True)
    F = {k: obj(c, fx, y, n) for k, n, y in forms}
    D = {k: obj(c, dx, y, n) for k, n, y in daos}
    ay = actor_y if actor_y is not None else sum(y for *_, y in forms) / len(forms)
    act = actor_c(c, 110, ay, actor_name)
    ax, aym = (act[0] + act[2]) / 2, (act[1] + act[3]) / 2
    for k, items in amsgs.items():
        b = F[k]
        y = mid(b)
        if abs(y - aym) < 30:
            pts = [(act[2], y), (b[0], y)]
        else:
            pts = [(act[2], aym), (250, y), (b[0], y)]
        c.line(pts, width=3)
        p, q = pts[-2], pts[-1]
        n = _nlines(items)
        c.label(((p[0] + q[0]) / 2, y - n * 13.5 - 12), _arrowed(items, "r"), size=22)
    for a, b, items in fmsgs:
        A, Bb = F[a], F[b]
        if abs(cx(A) - cx(Bb)) < 5:
            down = A[1] < Bb[1]
            p = (cx(A), A[3] if down else A[1])
            q = (cx(A), Bb[1] if down else Bb[3])
            c.line([p, q], width=3)
            c.label((cx(A) + 22, (p[1] + q[1]) / 2), _arrowed(items, "d" if down else "u"), size=22, anchor="lm")
        else:
            pts = link(c, A, Bb)
            msgs(c, pts, items, off=(0, -30))
    for f, d, items in dmsgs:
        A, Bb = F[f], D[d]
        pts = link(c, A, Bb)
        n = _nlines(items)
        if abs(mid(A) - mid(Bb)) < 5:
            c.label(((pts[0][0] + pts[1][0]) / 2, mid(A) - n * 13.5 - 12), _arrowed(items, "r"), size=22)
        else:
            above = mid(Bb) < mid(A)
            off = -(n * 13.5 + 22) if above else (n * 13.5 + 22)
            t = 0.5
            x = pts[0][0] + (pts[1][0] - pts[0][0]) * t
            y = pts[0][1] + (pts[1][1] - pts[0][1]) * t
            c.label((x, y + off), _arrowed(items, "r"), size=22)
    if note:
        c.text((20, ymax + 90), note, size=23, italic=True)
    return c.save(path)


# =========================================================================== 3b. lớp thiết kế cho một ca sử dụng
DEFAULT_USER = ["-id: int", "-fullName: String", "-position: String"]


class _Ports:
    """Cấp các điểm nối cách nhau trên một cạnh của hộp."""

    def __init__(self, box, lo=22, hi=15, gap=20):
        self.lo, self.hi, self.gap, self.used = box[1] + lo, box[3] - hi, gap, []

    def take(self, want):
        want = min(max(want, self.lo), self.hi)
        cands = sorted(range(int(self.lo), int(self.hi) + 1, 2), key=lambda y: abs(y - want))
        for y in cands:
            if all(abs(y - u) >= self.gap for u in self.used):
                self.used.append(y)
                return y
        self.used.append(want)
        return want

    def free(self, y):
        return self.lo <= y <= self.hi and all(abs(y - u) >= self.gap for u in self.used)


def _type_of(attr):
    m = re.match(r"^-\w+: (\w+)(\[\])?$", attr.strip())
    return m.group(1) if m else None


def design_uc(path, forms, daos, ents=(), ent_rels=(), form_links=None, note=None, form_ent=(),
              X=(60, 650, 1230), W=470, gap=90, dao_base=True, extra_dao_links=(), dao_ent=None, auto_user=True):
    """forms: [(key, Name, attrs, methods)]; daos: [(key, Name, methods, form_key)];
    ents: [(key, Name, attrs)]; ent_rels: [(container, part[, "gen"])] (thoi rỗng ở container);
    form_links: [(a, b)] mặc định nối tuần tự.

    Theo slide Chương 7: form có thuộc tính kiểu thực thể thì kết tập tới thực thể (thoi rỗng ở form),
    DAO nối liên kết thường tới thực thể nó xử lý. Hai loại này được suy tự động từ thuộc tính form
    và tên/kiểu trả về của DAO; form_ent, dao_ent bổ sung tay. auto_user: form nhận u: User thì có -user: User."""
    forms = [list(f) for f in forms]
    ents = [list(e) for e in ents]
    if auto_user:
        for f in forms:
            if any("u: User" in m for m in f[3]) and not any(_type_of(a) == "User" for a in f[2]):
                f[2] = ["-user: User", *f[2]]
    names = {e[1]: e[0] for e in ents}
    if "User" not in names and any(_type_of(a) == "User" for f in forms for a in f[2]):
        ents.append(["__user", "User", DEFAULT_USER])
        names["User"] = "__user"
    fe = list(form_ent)
    for key, name, attrs, methods in forms:
        for a in attrs:
            t = _type_of(a)
            if t in names and (key, names[t]) not in fe:
                fe.append((key, names[t]))
    if dao_ent is None:
        de = []
        for dk, dn, dm, fk in daos:
            base = dn[:-3] if dn.endswith("DAO") else dn
            if base in names:
                de.append((dk, names[base]))
                continue
            for t in re.findall(r"\):\s*(\w+)", " ".join(dm)):
                if t in names:
                    de.append((dk, names[t]))
                    break
    else:
        de = list(dao_ent)

    c = Canvas(1800, 3200)
    F, D, E = {}, {}, {}
    y = 20
    dao_bottom = 0
    for key, name, attrs, methods in forms:
        F[key] = class_box(c, X[1], y, name, attrs, methods, width=W)
        dy = max(y, dao_bottom + 40 if dao_bottom else y)
        for dk, dn, dm, fk in daos:
            if fk == key:
                D[dk] = class_box(c, X[2], dy, dn, [], dm, width=W)
                dy = D[dk][3] + 40
                dao_bottom = D[dk][3]
        y = max(F[key][3], dao_bottom) + gap
    # đường DAO — thực thể: ra cạnh trên/dưới DAO tới khoảng trống giữa hai form (hành lang)
    base_top = max(b[3] for b in D.values()) + 60 if D else 10 ** 6
    col = [*D.values()]
    fb = sorted(F.values(), key=lambda b: b[1])
    corridors = [(fb[i][3] + fb[i + 1][1]) / 2 for i in range(len(fb) - 1)] + [fb[-1][3] + 45]

    def clear(y0, y1, own):
        lo, hi = min(y0, y1), max(y0, y1)
        if hi > base_top - 10:
            return False
        return all(b is own or b[3] + 8 < lo or b[1] - 8 > hi for b in col)

    plan, used_c = {}, {}
    for dk, e in de:
        Db = D[dk]
        best = None
        for yc in corridors:
            edge_y = Db[1] if yc < Db[1] else Db[3]
            if Db[1] <= yc <= Db[3] or not clear(yc, edge_y, Db):
                continue
            sc = abs(yc - edge_y) + 60 * used_c.get(yc, 0)
            if best is None or sc < best[0]:
                best = (sc, yc, edge_y)
        if best:
            _, yc0, edge_y = best
            k = used_c.get(yc0, 0)
            used_c[yc0] = k + 1
            plan[dk] = (yc0 + (0, 16, -16, 32)[k % 4], edge_y)
    for yc0, n in used_c.items():          # hai đường chung một hành lang thì tách ±16
        if n >= 2:
            for dk, (yc, ey_) in list(plan.items()):
                if yc == yc0:
                    plan[dk] = (yc0 - 16, ey_)
    # xếp cột thực thể theo hành lang của DAO tương ứng để đường đi thẳng
    want = {}
    for dk, e in de:
        if dk in plan and e not in want:
            want[e] = plan[dk][0]
    holders = {}
    for f, e in fe:
        holders.setdefault(e, []).append(F[f][1] + 40)
    order = {k: i for i, (k, *_) in enumerate(ents)}

    def key_of(e, depth=0):
        if e in want:
            return want[e]
        if e in holders:
            return min(holders[e])
        for a, b, *_ in ent_rels:
            o = b if a == e else a if b == e else None
            if o is not None and o in want and depth == 0:
                return key_of(o, 1) + 1
        if e in holders:
            return min(holders[e])
        return 10 ** 5 + order[e]

    scratch = Canvas(800, 1600)
    heights = {k: class_box(scratch, 0, 0, n, a, [], width=W)[3] for k, n, a in ents}
    def simulate(seq):
        ey, tops = 20, {}
        for key, *_ in seq:
            tops[key] = max(ey, (want[key] - 45) if key in want else ey)
            ey = tops[key] + heights[key] + 70
        idx = {k: i for i, (k, *_) in enumerate(seq)}
        gut = sum(1 for a, b, *_ in ent_rels if abs(idx[a] - idx[b]) != 1)
        miss = sum(1 for k, v in want.items() if not (tops[k] + 25 <= v <= tops[k] + heights[k] - 18))
        return 2 * gut + 2 * miss + ey / 200, tops

    cands = [list(ents), sorted(ents, key=lambda t: (key_of(t[0]), order[t[0]]))]
    if "User" in names:                      # biến thể: User lên đầu, còn lại giữ thứ tự gốc
        u = names["User"]
        cands.append([t for t in ents if t[0] == u] + [t for t in ents if t[0] != u])
    best = min(cands, key=lambda q: simulate(q)[0])
    tops = simulate(best)[1]
    for key, name, attrs in best:
        E[key] = class_box(c, X[0], tops[key], name, attrs, [], width=W)
    ents = best
    PF = {k: _Ports(b) for k, b in F.items()}     # cạnh trái form
    PD = {k: _Ports(b) for k, b in D.items()}     # cạnh trái DAO
    PE = {k: _Ports(b) for k, b in E.items()}     # cạnh phải thực thể
    ymax = max(b[3] for b in [*F.values(), *D.values(), *E.values()])

    # form -> form
    keys = [k for k, *_ in forms]
    links = form_links if form_links is not None else list(zip(keys, keys[1:]))
    for a, b in links:
        edge(c, F[a], "bottom", F[b], "top", "assoc")

    # form -> DAO
    def to_dao(A, Bb, dk, extra=False):
        lo, hi = max(A[1] + 30, Bb[1] + 20), min(A[3] - 15, Bb[3] - 15)
        if lo <= hi:
            yy = (lo + hi) / 2
            if extra:
                yy = PD[dk].take(yy)
            else:
                PD[dk].used.append(yy)
            edge(c, A, "right", Bb, "left", "assoc", ta=(yy - A[1]) / (A[3] - A[1]), tb=(yy - Bb[1]) / (Bb[3] - Bb[1]))
        elif not extra:
            yy = min(max(mid(Bb), A[1] + 30), A[3] - 15)
            PD[dk].used.append(mid(Bb))
            edge(c, A, "right", Bb, "left", "assoc", ta=(yy - A[1]) / (A[3] - A[1]))
        else:
            ya = A[1] + 30 if mid(Bb) < A[1] else A[3] - 20
            yb = Bb[3] - 20 if mid(Bb) < A[1] else Bb[1] + 20
            PD[dk].used.append(yb)
            edge(c, A, "right", Bb, "left", "assoc", ta=(ya - A[1]) / (A[3] - A[1]), tb=(yb - Bb[1]) / (Bb[3] - Bb[1]))

    for dk, dn, dm, fk in daos:
        to_dao(F[fk], D[dk], dk)
    for fk, dk in extra_dao_links:
        to_dao(F[fk], D[dk], dk, extra=True)

    # DAO cha + cây kế thừa
    if dao_base and D:
        base = class_box(c, X[2], max(b[3] for b in D.values()) + 60, "DAO", ["#con: Connection"], ["+DAO()"], width=W)
        bus = X[2] + W + 32
        ys = []
        for b in D.values():
            c.line([(b[2], mid(b)), (bus, mid(b))], width=3)
            ys.append(mid(b))
        c.line([(bus, min(ys)), (bus, mid(base))], width=3)
        c.line([(bus, mid(base)), (base[2], mid(base))], width=3)
        c.head((bus, mid(base)), (base[2], mid(base)), "triangle")
        ymax = max(ymax, base[3])

    # thực thể: kết tập / kế thừa giữa các thực thể (máng bên trái)
    ek = [k for k, *_ in ents]
    g = 0
    for a, b, *kk in ent_rels:
        A, Bb = E[a], E[b]
        kind = kk[0] if kk else "agg"
        if abs(ek.index(a) - ek.index(b)) == 1:
            if A[1] < Bb[1]:
                edge(c, A, "bottom", Bb, "top", kind)
            else:
                edge(c, A, "top", Bb, "bottom", kind)
        else:
            gx = X[0] - 14 - 12 * g
            ya, yb = A[3] - 30 - 45 * g, Bb[1] + 45
            g += 1
            edge(c, A, "left", Bb, "left", kind, via=[(gx, ya), (gx, yb)],
                 ta=(ya - A[1]) / (A[3] - A[1]), tb=(yb - Bb[1]) / (Bb[3] - Bb[1]))

    # làn dọc trong khe trái (giữa cột thực thể và cột form), khe phải (giữa form và DAO)
    left_lanes = itertools.cycle([X[1] - 50 - 12 * i for i in range(6)])
    right_lanes = itertools.cycle([X[1] + W + 30, X[1] + W + 18, X[1] + W + 42, X[1] + W + 8])
    ex = X[0] + W  # cạnh phải cột thực thể

    def want_on(box, other):
        if mid(other) < box[1]:
            return box[1] + 30
        if mid(other) > box[3]:
            return box[3] - 20
        return (max(box[1], other[1]) + min(box[3], other[3])) / 2

    # form ◇— thực thể (dạng đích chung: các form cùng giữ một thực thể đi chung một làn)
    by_ent = {}
    for f, e in fe:
        by_ent.setdefault(e, []).append(f)
    for e, fl in by_ent.items():
        Eb = E[e]
        if len(fl) == 1:
            A = F[fl[0]]
            lo, hi = max(A[1], Eb[1]) + 25, min(A[3], Eb[3]) - 18
            yy = (lo + hi) / 2
            if lo <= hi and PF[fl[0]].free(yy) and PE[e].free(yy):
                PF[fl[0]].used.append(yy)
                PE[e].used.append(yy)
                c.line([(A[0], yy), (ex, yy)], width=3)
                c.head((ex, yy), (A[0], yy), "diamond")
                continue
        x = next(left_lanes)
        ys = []
        for f in fl:
            yf = PF[f].take(want_on(F[f], Eb))
            c.line([(F[f][0], yf), (x, yf)], width=3)
            c.head((x, yf), (F[f][0], yf), "diamond")
            ys.append(yf)
        ye = PE[e].take(sum(ys) / len(ys))
        c.line([(x, min(ys + [ye])), (x, max(ys + [ye]))], width=3)
        c.line([(x, ye), (ex, ye)], width=3)

    # DAO — thực thể (liên kết thường)
    exits = {}
    for dk, e in de:
        Db, Eb = D[dk], E[e]
        if dk in plan:
            yc, edge_y = plan[dk]
            xe = Db[0] + 40 + 26 * exits.get(dk, 0)
            exits[dk] = exits.get(dk, 0) + 1
            pts = [(xe, edge_y), (xe, yc)]
        else:                                  # dự phòng: ra cạnh trái, đi làn khe phải
            yd = PD[dk].take(Db[3] - 18)
            yc = min(corridors, key=lambda v: abs(v - yd))
            xr = next(right_lanes)
            pts = [(Db[0], yd), (xr, yd), (xr, yc)]
        if PE[e].free(yc):
            PE[e].used.append(yc)
            pts.append((ex, yc))
        else:
            xl = next(left_lanes)
            ye = PE[e].take(yc)
            pts += [(xl, yc), (xl, ye), (ex, ye)]
        c.line(pts, width=3)
        ymax = max(ymax, yc + 10)

    if note:
        c.text((20, ymax + 30), note, size=23, italic=True)
    return c.save(path)


# =========================================================================== 5a. gói
def package_diagram(path, pkg, views, daos, models):
    c = Canvas(1760, 1400)
    rows_v = math.ceil(len(views) / 2)
    rows_m = max(math.ceil(len(daos) / 2), math.ceil(len(models) / 2))
    vy1, vy2 = 170, 170 + 70 + rows_v * 32 + 20
    my1 = vy2 + 140
    my2 = my1 + 70 + rows_m * 32 + 20
    package(c, (20, 70, 1200, my2 + 40), pkg, fill=None)
    package(c, (60, vy1, 1160, vy2), f"{pkg}.view", stereo="boundary", items=views, cols=2)
    package(c, (60, my1, 580, my2), f"{pkg}.dao", stereo="control", items=daos, cols=2)
    package(c, (700, my1, 1160, my2), f"{pkg}.model", stereo="entity", items=models, cols=2)
    package(c, (1320, vy1 + 60, 1720, vy1 + 160), "javax.swing", fill=LIGHT)
    package(c, (1320, my1 + 40, 1720, my1 + 140), "java.sql", fill=LIGHT)

    def dep(pts, at_):
        c.arrow(pts, kind="open", dashed=True)
        c.label(at_, "«import»", size=21, italic=True)

    dep([(320, vy2), (320, my1 - 44)], (400, (vy2 + my1) / 2 - 20))
    dep([(1040, vy2), (1040, my1)], (1120, (vy2 + my1) / 2))
    dep([(580, my2 - 60), (700, my2 - 60)], (640, my2 - 85))
    dep([(1160, vy1 + 110), (1320, vy1 + 110)], (1240, vy1 + 85))
    yb = my2 + 90
    dep([(320, my2), (320, yb), (1520, yb), (1520, my1 + 140)], (900, yb - 22))
    return c.save(path)


# =========================================================================== 5b. triển khai
def deploy(path, pkg, clients, db_label):
    """clients: 1–2 tên máy khách, ví dụ ["PC khách hàng", "PC nhân viên"]."""
    c = Canvas(1760, 1250)
    c.text((20, 10), "Tầng trình diễn (Client)", size=26, bold=True)
    c.text((640, 10), "Tầng nghiệp vụ (J2EE Application Server)", size=26, bold=True)
    c.text((1330, 10), "Tầng dữ liệu", size=26, bold=True)
    tops = [110, 560] if len(clients) == 2 else [400]
    for y, name in zip(tops, clients):
        node(c, (20, y, 480, y + 290), name, stereo="device")
        component(c, (50, y + 110, 440, y + 260), "Trình duyệt web\n(HTML / JS)", stereo="execution env", size=21)
    node(c, (600, 110, 1220, 1130), "Máy chủ ứng dụng", stereo="device")
    c.text((910, 190), "(GlassFish / WildFly – Java EE)", size=22, italic=True, anchor="mt")
    group(c, (630, 270, 1190, 610), "Web Container", size=23)
    component(c, (660, 310, 1160, 440), f"JSP / Servlet\n({pkg}.view: các trang *Frm)", size=21)
    component(c, (660, 460, 1160, 590), "Controller Servlet\n(nhận request, điều hướng)", size=21)
    group(c, (630, 660, 1190, 1000), "EJB Container", size=23)
    component(c, (660, 700, 1160, 830), f"Session Bean / DAO\n({pkg}.dao)", size=21)
    component(c, (660, 850, 1160, 980), f"Entity / JPA\n({pkg}.model)", size=21)
    block(c, (660, 1030, 1160, 1100), f"«artifact» {pkg}.ear", size=22, bold=False, fill=LIGHT, radius=0, width=2)
    node(c, (1330, 300, 1720, 760), "Máy chủ CSDL", stereo="device")
    component(c, (1355, 420, 1695, 560), "MySQL Server\n8.x", stereo="DBMS", size=21)
    block(c, (1355, 600, 1695, 720), f"«artifact»\n{db_label}", size=21, bold=False, fill=LIGHT, radius=0, width=2)

    def wire(pts, label, at):
        c.line(pts, width=3)
        c.label(at, label, size=22, bold=True)

    for y in tops:
        wire([(480, y + 170), (600, y + 170)], "HTTP/HTTPS", (540, y + 140))
    wire([(1220, 520), (1330, 520)], "JDBC\nTCP/IP", (1275, 470))
    c.arrow([(910, 590), (910, 700)], kind="open", dashed=True)
    c.label((990, 645), "gọi", size=21, italic=True)
    return c.save(path)
