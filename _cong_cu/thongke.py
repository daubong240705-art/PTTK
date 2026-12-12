"""Bộ sinh chung cho chức năng thống kê 2 hoặc 3 mức (danh sách X → các giao dịch của X → chi tiết giao dịch).

Dùng trong các deXX.py:
    from thongke import scen1_of, stat_figs, stat_scen
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

from pttk_lib import AP, comm, design_uc, usecase_diagram

HERE = Path(__file__).resolve().parent


def scen1_of(de_file: str, rep=()) -> dict:
    """Lấy nguyên kịch bản 1 (scen1) từ script của một đề đã giải; rep = [(chuỗi cũ, chuỗi mới)]."""
    s = (HERE / de_file).read_text(encoding="utf-8")
    for a, b in rep:
        s = s.replace(a, b)
    a = s.index("    scen1=dict(") + len("    scen1=")
    b = s.index("    scen2=dict(")
    return eval(s[a:b].rstrip().rstrip(","))  # noqa: S307 – mã của chính bộ công cụ


def copy_figs(root: Path, src_dir: str, pairs):
    """Chép hình của đề khác: pairs = [(tên nguồn, tên đích)] hoặc tên giống nhau."""
    src = root.parent / src_dir / "hinh"
    for p in pairs:
        a, b = (p, p) if isinstance(p, str) else p
        shutil.copy(src / a, root / "hinh" / b)


def _sig(name, args, ret):
    """Chữ ký phương thức DAO, ngắt dòng cho vừa ô 470 px."""
    one = f"+{name}({args}): {ret}"
    if len(one) <= 34:
        return [one]
    if len(f"+{name}({args}):") <= 34:
        return [f"+{name}({args}):", f"    {ret}"]
    parts = [p.strip() for p in args.split(",")]
    lines, cur = [f"+{name}("], "    "
    for i, p in enumerate(parts):
        piece = p + ("," if i < len(parts) - 1 else f"): {ret}")
        if len(cur) + len(piece) + 1 > 34 and cur.strip():
            lines.append(cur.rstrip())
            cur = "    "
        cur += piece + " "
    lines.append(cur.rstrip())
    return lines


def stat_figs(H, *, system, actor1, main1, subs1=(), extends1=(), actor2="NV quản lí", title,
              X, var, stat_attrs, x_attrs, L2, L3=None, extra_ents=(), extra_rels=(), sel_btn=None):
    """Vẽ h1 (use case cả hai chức năng), h4, h6 (chức năng thống kê). Trả về tên lớp cho biểu đồ gói.

    X: tên lớp đối tượng thống kê (Supplier, Customer, Item…); var: biến của XStat (ss, cs, is…).
    L2: dict(frm, what, var, dao, m, click, tbl, uc, show)   – mức 2: các giao dịch của X.
    L3: dict(frm, dao, m, ret, attrs, show, uc) hoặc None    – mức 3: chi tiết một giao dịch.
    """
    XS, xl = X + "Stat", X[0].lower()
    frm1, dao1, m1 = X + "StatFrm", X + "StatDAO", f"get{X}Stat"
    # ---------------- 1a
    subs = list(subs1) + [("dn", "Đăng nhập", "tk", 500), ("tg", "Chọn khoảng thời\ngian thống kê", "tk", 680),
                          ("lan", L2["uc"], "tk", 880, "extend")]
    ext = list(extends1) + ([("hd", L3["uc"], "lan")] if L3 else [])
    usecase_diagram(H / "h1-usecase.png", system, actors=[("a1", actor1, 150), ("a2", actor2, 640)],
                    mains=[main1, ("tk", title.replace(" theo ", "\ntheo ", 1), "a2", 700)], subs=subs, extends=ext)
    # ---------------- 3a
    forms = [("home", ":ManagerHomeFrm", 120), ("sel", ":SelectStatFrm", 400), ("f1", ":" + frm1, 720),
             ("f2", ":" + L2["frm"], 1040)]
    daos = [("d1", ":" + dao1, 720), ("d2", ":" + L2["dao"], 1040)]
    sel_label = "chọn TK " + title.replace("Thống kê ", "", 1).replace(" theo ", "\ntheo ", 1)
    amsgs = {"home": [("1: chọn menu Xem báo cáo", True)], "sel": [(f"3: {sel_label}", True)],
             "f1": [("5: chọn ngày bắt đầu, kết thúc,\nclick Thống kê", True), (f"7: {L2['click1']}", True)]}
    fmsgs = [("home", "sel", [("2: SelectStatFrm(u)", True)]), ("sel", "f1", [(f"4: {frm1}(u)", True)]),
             ("f1", "f2", [(f"8: {L2['frm']}(u, {var}, start, end)", True)])]
    dmsgs = [("f1", "d1", [(f"6: {m1}(start, end)", True)]),
             ("f2", "d2", [(f"9: {L2['m']}(\n{var}, start, end)", True)])]
    if L3:
        forms.append(("f3", ":" + L3["frm"], 1340))
        same = L3["dao"] == L2["dao"]
        if not same:
            daos.append(("d3", ":" + L3["dao"], 1340))
        amsgs["f2"] = [(f"10: {L2['click']}", True)]
        amsgs["f3"] = [(f"13: {L3['show']}", False)]
        fmsgs.append(("f2", "f3", [(f"11: {L3['frm']}(u, {L2['var']})", True)]))
        dmsgs.append(("f3", "d2" if same else "d3", [(f"12: {L3['m']}({L2['var']})", True)]))
    else:
        amsgs["f2"] = [(f"10: {L2['show']}", False)]
    comm(H / "h4-giao-tiep-2.png", title, actor2, forms=forms, daos=daos, amsgs=amsgs, fmsgs=fmsgs, dmsgs=dmsgs)
    # ---------------- 3b
    W = L2["what"]
    dforms = [("home", "ManagerHomeFrm", ["-user: User", "-btnReport: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
              ("sel", "SelectStatFrm", [sel_btn or f"-btn{X}Stat: JButton"], ["+SelectStatFrm(u: User)", AP]),
              ("f1", frm1, ["-txtStart: JTextField", "-txtEnd: JTextField", "-btnStat: JButton", "-tblStat: JTable",
                            f"-list: {XS}[]"], [f"+{frm1}(u: User)", AP]),
              ("f2", L2["frm"], [f"-stat: {XS}", f"-{L2['tbl']}: JTable", f"-list: {W}[]"],
               [f"+{L2['frm']}(u: User,", f"    {var}: {XS}, start: Date,", "    end: Date)"]
               + ([AP] if L3 else []))]
    m2 = _sig(L2["m"], f"{xl}: {X}, start: Date, end: Date", f"{W}[]")
    ddaos = [("d1", dao1, _sig(m1, "start: Date, end: Date", f"{XS}[]"), "f1")]
    extra_links = []
    if L3:
        dforms.append(("f3", L3["frm"], L3["attrs"], [f"+{L3['frm']}(u: User,", f"    {L2['var']}: {W})"]))
        m3 = _sig(L3["m"], f"{L2['var']}: {W}", L3["ret"])
        if L3["dao"] == L2["dao"]:
            ddaos.append(("d2", L2["dao"], m2 + m3, "f2"))
            extra_links.append(("f3", "d2"))
        else:
            ddaos += [("d2", L2["dao"], m2, "f2"), ("d3", L3["dao"], m3, "f3")]
    else:
        ddaos.append(("d2", L2["dao"], m2, "f2"))
    ents = [("st", XS, stat_attrs), ("x", X, x_attrs)] + list(extra_ents)
    rels = [("st", "x", "gen")] + list(extra_rels)
    design_uc(H / "h6-thiet-ke-2.png", forms=dforms, daos=ddaos, extra_dao_links=extra_links, ents=ents,
              ent_rels=rels,
              note=f"{XS} kế thừa {X}, chứa số liệu thống kê (không lưu bảng riêng). Thoi rỗng ở lớp chứa.")
    views = ["ManagerHomeFrm", "SelectStatFrm", frm1, L2["frm"]] + ([L3["frm"]] if L3 else [])
    dao_names = [dao1, L2["dao"]] + ([L3["dao"]] if L3 and L3["dao"] != L2["dao"] else [])
    models = [XS] + [e[1] for e in ents if e[1] != XS]
    return views, dao_names, models


def stat_scen(*, name, person, sel, dates, table, click1, l2, click2=None, l3=None, exc=None):
    """Kịch bản thống kê dạng bảng."""
    steps = [f"1. {person} chọn menu **Xem báo cáo**, rồi chọn **{sel}**.",
             "2. Giao diện thống kê hiện ra: ô ngày bắt đầu, ngày kết thúc, nút **Thống kê**, bảng kết quả.",
             f"3. {person} nhập {dates}, bấm **Thống kê**.",
             f"4. Hệ thống hiện bảng {table}",
             f"5. {person} click {click1}.",
             f"6. Hệ thống hiện {l2}"]
    if click2:
        steps += [f"7. {person} click {click2}.", f"8. Hệ thống hiện {l3}"]
    return dict(name=name, rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", f"NV quản lí {person} đã đăng nhập."),
        ("Hậu điều kiện", f"{person} xem được thống kê" + (" và chi tiết các giao dịch." if not click2 else
                                                          ", các giao dịch và chi tiết giao dịch.")),
        ("Kịch bản chính", steps),
        ("Ngoại lệ", [exc or f"4.1. Không có dữ liệu trong khoảng thời gian: hệ thống báo, {person} chọn lại."]),
    ])


DEPLOY = ("Tầng trình diễn: trình duyệt của {a} và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE (Web container "
          "chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ MySQL, kết nối qua JDBC.")


# Chức năng 1 dùng lại từ đề đã giải: thư mục nguồn, script nguồn, lớp cho biểu đồ gói, use case
UC1 = {
    "dk_qlst": dict(src="De 07", de="de07.py", actor="Khách hàng", f1="Đăng kí thành viên",
                    main=("dk", "Đăng kí\nthành viên", "a1", 200), subs=[], ext=[],
                    pkg=(["CustomerHomeFrm", "RegisterMemberFrm"], ["CustomerDAO"], ["Customer"])),
    "dk_lib": dict(src="De 02", de="de02.py", actor="Bạn đọc", f1="Đăng kí làm thẻ bạn đọc",
                   main=("dk", "Đăng kí làm\nthẻ bạn đọc", "a1", 200), subs=[], ext=[],
                   pkg=(["ReaderHomeFrm", "RegisterCardFrm"], ["ReaderDAO"], ["Reader", "Card"])),
    "tim_item": dict(src="De 09", de="de09.py", actor="Khách hàng", f1="Tìm kiếm mặt hàng",
                     main=("tim", "Tìm kiếm mặt hàng", "a1", 200), subs=[("ct", "Xem chi tiết\nmặt hàng", "tim", 200)],
                     ext=[], pkg=(["CustomerHomeFrm", "SearchItemFrm", "ItemDetailFrm"], ["ItemDAO"], [])),
    "tim_shop": dict(src="De 34", de="de34.py", actor="Khách hàng", f1="Tìm kiếm mặt hàng",
                     main=("tim", "Tìm kiếm mặt hàng", "a1", 200), subs=[("ct", "Xem chi tiết\nmặt hàng", "tim", 200)],
                     ext=[], pkg=(["CustomerHomeFrm", "SearchItemFrm", "ItemDetailFrm"], ["ItemDAO"], [])),
    "tim_phim": dict(src="De 15", de="de15.py", actor="Khách hàng", f1="Tìm kiếm thông tin phim",
                     main=("tim", "Tìm kiếm\nthông tin phim", "a1", 200), subs=[("ct", "Xem chi tiết phim", "tim", 200)],
                     ext=[], pkg=(["CustomerHomeFrm", "SearchMovieFrm", "MovieDetailFrm"], ["MovieDAO"], [])),
    "tim_mon": dict(src="De 22", de="de22.py", actor="Khách hàng", f1="Tìm kiếm thông tin món ăn",
                    main=("tim", "Tìm kiếm\nthông tin món ăn", "a1", 200),
                    subs=[("ct", "Xem chi tiết món ăn", "tim", 200)], ext=[],
                    pkg=(["CustomerHomeFrm", "SearchDishFrm", "DishDetailFrm"], ["DishDAO"], [])),
}

SYS = {"QLST": ("Hệ thống quản lý siêu thị điện máy QLST", "qlst"),
       "LibMan": ("Hệ thống quản lý thư viện LibMan", "libman"),
       "ShopMan": ("Hệ thống bán hàng bách hóa trực tuyến ShopMan", "shopman"),
       "CineMan": ("Hệ thống quản lý rạp chiếu phim CineMan", "cineman"),
       "RestMan": ("Hệ thống quản lý nhà hàng RestMan", "restman")}


def build_stat_exam(ROOT, *, de, system, uc1, f2, grid, stat, scen2, ent_bullets, scen1_rep=(), sizes=None):
    """Dựng trọn một đề: chức năng 1 lấy lại từ đề cũ, chức năng 2 là thống kê."""
    from pttk_lib import class_grid, deploy, package_diagram
    from wordlib import to_pdf, write_exam
    ROOT = Path(ROOT)
    H = ROOT / "hinh"
    H.mkdir(parents=True, exist_ok=True)
    u = UC1[uc1]
    copy_figs(ROOT, "Bai lam thu - " + u["src"], ["h3-giao-tiep-1.png", "h5-thiet-ke-1.png"])
    class_grid(H / "h2-lop-phan-tich.png", *grid)
    views, daos, models = stat_figs(H, system=system, actor1=u["actor"], main1=u["main"], subs1=u["subs"],
                                    extends1=u["ext"], title=f2, **stat)
    pv, pd, pm = u["pkg"]
    title, pkg = SYS[system]
    package_diagram(H / "h7-goi.png", pkg, pv + views, ["DAO"] + pd + daos,
                    ["User"] + [m for m in pm if m not in models] + models)
    a1 = u["actor"].lower()
    deploy(H / "h8-trien-khai.png", pkg, [f"PC {a1}", "PC nhân viên quản lí"], f"{pkg}_db (tbl...)")
    L2, L3 = stat["L2"], stat.get("L3")
    more = L2["uc"].replace("\n", " ").lower() + (" và " + L3["uc"].replace("\n", " ").lower() if L3 else "")
    spec = dict(
        de=de, system=system, title=title, f1=u["f1"], f2=f2,
        intro=f"Hai chức năng: (1) {a1} **{u['f1'][0].lower() + u['f1'][1:]}**; (2) NV quản lí "
              f"**{f2[0].lower() + f2[1:]}**. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế "
              "thừa DAO), lớp thực thể.",
        uc_para=f"Tác nhân: {u['actor']}, NV quản lí. «include»: các bước bắt buộc; «extend»: {more} chỉ xảy ra khi "
                "NV click vào một dòng.",
        scen1=scen1_of(u["de"], scen1_rep), scen2=scen2, ent_bullets=ent_bullets,
        deploy_para=DEPLOY.format(a=a1),
        sizes=sizes or {"h2": 10, "h3": 7, "h4": 12, "h5": 7, "h6": 15},
    )
    out = write_exam(ROOT, spec)
    print(out, to_pdf(out))
