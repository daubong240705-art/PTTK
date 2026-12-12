"""Hình cho bản rút gọn Đề 27 (60 phút, bỏ Câu 4). Chạy: python -X utf8 hinh_rutgon.py <thư_mục_ra>"""
from __future__ import annotations

import sys
from pathlib import Path

import hinh_de27
import thiet_ke
from extra import actor_c, link, msgs, obj, package
from uml import LIGHT, Canvas, class_box, edge

OUT = Path(sys.argv[1])
AP = "+actionPerformed(e: ActionEvent)"


def at(box, y):
    return (y - box[1]) / (box[3] - box[1])


def mult(c, pts, ma, mb):
    for m, p, q in ((ma, pts[0], pts[1]), (mb, pts[-1], pts[-2])):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
        ux, uy = dx / n, dy / n
        c.label((p[0] + ux * 28 - uy * 24, p[1] + uy * 28 + ux * 24), m, size=24, bg=False, bold=True)


# ------------------------------------------------------------------ Câu 2b: lớp phân tích (9 lớp)
def h_lop_phan_tich():
    c = Canvas(1760, 1400)
    X, W = [20, 640, 1260], 440
    A = {
        "appt": ("Appointment", ["-appointmentTime", "-createdTime", "-status", "-note"]),
        "cus": ("Customer", ["-fullName", "-phone", "-address", "-email"]),
        "tech": ("Technician", ["-fullName", "-phone", "-specialty"]),
        "user": ("User", ["-username", "-password", "-fullName", "-position"]),
        "ro": ("RepairOrder", ["-receiveDate", "-licensePlate", "-carModel", "-status", "-note"]),
        "us": ("UsedService", ["-price", "-quantity"]),
        "sp": ("SparePart", ["-name", "-unit", "-price", "-quantity"]),
        "usp": ("UsedSparePart", ["-price", "-quantity"]),
        "svc": ("Service", ["-name", "-price", "-description"]),
    }
    grid = [["appt", "cus", "tech"], ["user", "ro", "us"], ["sp", "usp", "svc"]]
    B, y = {}, 20
    for row in grid:
        bottom = y
        for col, k in enumerate(row):
            B[k] = class_box(c, X[col], y, A[k][0], A[k][1], (), width=W)
            bottom = max(bottom, B[k][3])
        y = bottom + 130

    def mid(b):
        return (b[1] + b[3]) / 2

    def cx(b):
        return (b[0] + b[2]) / 2

    rels = [
        ([(B["appt"][2], mid(B["appt"])), (B["cus"][0], mid(B["appt"]))], "*", "1"),
        ([(cx(B["cus"]), B["cus"][3]), (cx(B["cus"]), B["ro"][1])], "1", "*"),
        ([(B["user"][2], mid(B["user"])), (B["ro"][0], mid(B["user"]))], "1", "*"),
        ([(B["ro"][2], mid(B["us"])), (B["us"][0], mid(B["us"]))], "1", "*"),
        ([(cx(B["tech"]), B["tech"][3]), (cx(B["tech"]), B["us"][1])], "1", "*"),
        ([(cx(B["ro"]), B["ro"][3]), (cx(B["ro"]), B["usp"][1])], "1", "*"),
        ([(cx(B["us"]), B["us"][3]), (cx(B["us"]), B["svc"][1])], "*", "1"),
        ([(B["usp"][0], mid(B["usp"])), (B["sp"][2], mid(B["usp"]))], "*", "1"),
    ]
    for pts, ma, mb in rels:
        c.line(pts, width=3)
        mult(c, pts, ma, mb)
    return c.save(OUT / "h2-lop-phan-tich.png")


# ------------------------------------------------------------------ Câu 3a: giao tiếp
def actor_links(c, act, boxes, xbus=250):
    """Nối tác nhân tới từng form: đoạn xiên ngắn rồi đoạn ngang tới form (nhãn đặt trên đoạn ngang)."""
    ax, ay = (act[0] + act[2]) / 2, (act[1] + act[3]) / 2
    out = []
    for b in boxes:
        y = (b[1] + b[3]) / 2
        if abs(y - ay) < 5:
            pts = link(c, act, b)
        else:
            pts = [(act[2], ay), (xbus, y), (b[0], y)]
            c.line(pts, width=3)
        out.append(pts)
    return out


def above(c, pts, items, seg=-1, dy=None, size=22):
    """Nhãn thông điệp đặt ngay trên đoạn ngang `seg`."""
    seg = len(pts) - 2 if seg == -1 else seg
    n = sum(t.count("\n") + 1 for t, _ in items)
    dy = dy if dy is not None else -(n * (size + 5)) / 2 - 10
    msgs(c, pts, items, seg=seg, off=(0, dy), size=size)


def h_gt_dat_lich():
    c = Canvas(1760, 1000)
    c.text((20, 10), "sd Đặt lịch hẹn trực tuyến", size=26, bold=True)
    kh = actor_c(c, 110, 480, "Khách hàng")
    home = obj(c, 780, 140, ":CustomerHomeFrm")
    book = obj(c, 780, 480, ":BookAppointmentFrm")
    info = obj(c, 780, 840, ":CustomerInfoFrm")
    adao = obj(c, 1480, 480, ":AppointmentDAO")
    cdao = obj(c, 1480, 840, ":CustomerDAO")
    p1, p2, p3 = actor_links(c, kh, [home, book, info])
    above(c, p1, [("1: chọn menu Đặt lịch hẹn", True)])
    above(c, p2, [("3: chọn ngày", True), ("5: chọn giờ, click Tiếp tục", True)])
    above(c, p3, [("7: nhập thông tin cá nhân,\nclick Xác nhận", True), ("11: thông báo thành công", False)])
    p = link(c, home, book)
    msgs(c, p, [("2: BookAppointmentFrm()", True)], off=(175, 0))
    p = link(c, book, info)
    msgs(c, p, [("6: CustomerInfoFrm(time)", True)], off=(170, 0))
    p = link(c, book, adao)
    above(c, p, [("4: getBookedTime(date)", True)])
    p = link(c, info, adao)
    msgs(c, p, [("10: addAppointment(a)", True)], t=0.55, off=(140, 30))
    p = link(c, info, cdao)
    above(c, p, [("8: getCustomerByPhone(phone)", True), ("9: [chưa có] addCustomer(c)", True)])
    return c.save(OUT / "h3-giao-tiep-dat-lich.png")


def h_gt_nhan_xe():
    c = Canvas(1760, 1420)
    c.text((20, 10), "sd Nhận xe vào sửa", size=26, bold=True)
    nv = actor_c(c, 110, 700, "NV bán hàng")
    home = obj(c, 800, 120, ":SaleHomeFrm")
    scus = obj(c, 800, 480, ":SearchCustomerFrm")
    rcar = obj(c, 800, 900, ":ReceiveCarFrm")
    stech = obj(c, 800, 1300, ":SelectTechnicianFrm")
    cdao = obj(c, 1500, 480, ":CustomerDAO")
    sdao = obj(c, 1500, 780, ":ServiceDAO")
    pdao = obj(c, 1500, 1020, ":SparePartDAO")
    tdao = obj(c, 1500, 1200, ":TechnicianDAO")
    rdao = obj(c, 1500, 1380, ":RepairOrderDAO")

    p1, p2, p3, p4 = actor_links(c, nv, [home, scus, rcar, stech])
    above(c, p1, [("1: chọn menu Nhận xe", True)])
    above(c, p2, [("3: nhập tên KH, click Tìm", True), ("5: [chưa có] nhập thông tin KH,\nclick Thêm mới", True),
                  ("7: chọn khách hàng", True)])
    above(c, p3, [("9*: nhập tên DV/PT, click Tìm", True), ("12*: chọn DV/PT, nhập SL", True),
                  ("13: nhập biển số, click Chọn NV KT", True)])
    above(c, p4, [("16: chọn NV KT cho từng DV,\nclick Xác nhận", True), ("18: thông báo thành công", False)])
    p = link(c, home, scus)
    msgs(c, p, [("2: SearchCustomerFrm(u)", True)], off=(165, 0))
    p = link(c, scus, rcar)
    msgs(c, p, [("8: ReceiveCarFrm(u, c)", True)], off=(155, 0))
    p = link(c, rcar, stech)
    msgs(c, p, [("14: SelectTechnicianFrm(u, o)", True)], off=(195, 0))
    p = link(c, scus, cdao)
    above(c, p, [("4: searchCustomer(name)", True), ("6: [chưa có] addCustomer(c)", True)])
    p = link(c, rcar, sdao)
    msgs(c, p, [("10*: searchService(key)", True)], t=0.45, off=(0, -34))
    p = link(c, rcar, pdao)
    msgs(c, p, [("11*: searchSparePart(key)", True)], t=0.45, off=(0, 36))
    p = link(c, stech, tdao)
    msgs(c, p, [("15: getAllTechnician()", True)], t=0.45, off=(0, -34))
    p = link(c, stech, rdao)
    msgs(c, p, [("17: addRepairOrder(o)", True)], t=0.45, off=(0, 34))
    c.text((20, 1440), "Dấu *: thông điệp lặp cho mỗi dịch vụ / phụ tùng khách yêu cầu.", size=23, italic=True)
    return c.save(OUT / "h4-giao-tiep-nhan-xe.png")


# ------------------------------------------------------------------ Câu 3b: lớp thiết kế
def h_tk_dat_lich():
    c = Canvas(1760, 1300)
    X, W = [20, 620, 1220], 500
    home = class_box(c, X[0], 20, "CustomerHomeFrm", ["-btnBook: JButton"], ["+CustomerHomeFrm()", AP], width=W)
    book = class_box(c, X[1], 20, "BookAppointmentFrm",
                     ["-txtDate: JTextField", "-cbxTime: JComboBox", "-btnNext: JButton"],
                     ["+BookAppointmentFrm()", AP], width=W)
    info = class_box(c, X[2], 20, "CustomerInfoFrm",
                     ["-time: Date", "-txtName: JTextField", "-txtPhone: JTextField", "-btnConfirm: JButton"],
                     ["+CustomerInfoFrm(time: Date)", AP], width=W)
    y2 = info[3] + 110
    adao = class_box(c, X[1], y2, "AppointmentDAO", [],
                     ["+getBookedTime(date: Date): List<Date>", "+addAppointment(a: Appointment): boolean"],
                     width=W)
    cdao = class_box(c, X[2], y2, "CustomerDAO", [],
                     ["+getCustomerByPhone(phone: String):", "    Customer", "+addCustomer(c: Customer): boolean"],
                     width=W)
    dao = class_box(c, X[0], y2, "DAO", ["#con: Connection"], ["+DAO()"], width=W)
    y3 = max(adao[3], cdao[3]) + 110
    appt = class_box(c, X[1], y3, "Appointment",
                     ["-id: int", "-appointmentTime: Date", "-status: String", "-customer: Customer"], (), width=W)
    cus = class_box(c, X[2], y3, "Customer",
                    ["-id: int", "-fullName: String", "-phone: String", "-email: String"], (), width=W)
    edge(c, home, "right", book, "left", "assoc", ta=at(home, 100), tb=at(book, 100))
    edge(c, book, "right", info, "left", "assoc", ta=at(book, 100), tb=at(info, 100))
    edge(c, book, "bottom", adao, "top", "assoc", ta=0.4, tb=0.4)
    edge(c, info, "bottom", cdao, "top", "assoc", ta=0.6, tb=0.6)
    gy = (info[3] + adao[1]) / 2
    edge(c, info, "bottom", adao, "top", "assoc", via=[(info[0] + W * 0.15, gy), (adao[0] + W * 0.85, gy)],
         ta=0.15, tb=0.85)
    ym = (adao[1] + adao[3]) / 2
    edge(c, adao, "left", dao, "right", "gen", ta=at(adao, ym), tb=at(dao, ym))
    gy2 = (cdao[3] + cus[1]) / 2
    edge(c, cdao, "bottom", dao, "bottom", "gen", via=[(cdao[0] + W * 0.15, gy2), (dao[0] + W * 0.5, gy2)],
         ta=0.15, tb=0.5)
    ya = (appt[1] + appt[3]) / 2
    edge(c, appt, "right", cus, "left", "agg", ta=at(appt, ya), tb=at(cus, ya))
    c.text((20, max(appt[3], cus[3]) + 30), "Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; "
           "tam giác rỗng: kế thừa; thoi rỗng: Appointment chứa Customer.", size=23, italic=True)
    return c.save(OUT / "h5-thiet-ke-dat-lich.png")


def h_tk_nhan_xe():
    c = Canvas(1760, 1700)
    X, W = [80, 660, 1240], 480
    home = class_box(c, X[0], 20, "SaleHomeFrm", ["-user: User", "-btnReceiveCar: JButton"],
                     ["+SaleHomeFrm(u: User)", AP], width=W)
    scus = class_box(c, X[1], 20, "SearchCustomerFrm",
                     ["-txtName: JTextField", "-tblCustomer: JTable", "-btnAddNew: JButton"],
                     ["+SearchCustomerFrm(u: User)", AP], width=W)
    cdao = class_box(c, X[2], 20, "CustomerDAO", [],
                     ["+searchCustomer(name: String):", "    Customer[]", "+addCustomer(c: Customer): boolean"],
                     width=W)
    y2 = max(scus[3], cdao[3], home[3]) + 110
    rcar = class_box(c, X[1], y2, "ReceiveCarFrm",
                     ["-customer: Customer", "-txtLicensePlate: JTextField", "-txtKey: JTextField",
                      "-tblResult: JTable", "-tblSelected: JTable", "-order: RepairOrder"],
                     ["+ReceiveCarFrm(u: User, c: Customer)", AP], width=W)
    sdao = class_box(c, X[2], y2, "ServiceDAO", [], ["+searchService(key: String):", "    Service[]"], width=W)
    pdao = class_box(c, X[2], sdao[3] + 50, "SparePartDAO", [],
                     ["+searchSparePart(key: String):", "    SparePart[]"], width=W)
    ro = class_box(c, X[0], y2, "RepairOrder",
                   ["-id: int", "-receiveDate: Date", "-licensePlate: String", "-status: String",
                    "-customer: Customer", "-saleStaff: User", "-services: UsedService[]",
                    "-spareParts: UsedSparePart[]"], (), width=W)
    y3 = max(rcar[3], pdao[3], ro[3]) + 110
    stech = class_box(c, X[1], y3, "SelectTechnicianFrm",
                      ["-order: RepairOrder", "-tblAssign: JTable", "-btnConfirm: JButton"],
                      ["+SelectTechnicianFrm(u: User,", "    o: RepairOrder)", AP], width=W)
    tdao = class_box(c, X[2], y3, "TechnicianDAO", [], ["+getAllTechnician(): Technician[]"], width=W)
    rdao = class_box(c, X[2], tdao[3] + 50, "RepairOrderDAO", [],
                     ["+addRepairOrder(o: RepairOrder):", "    boolean"], width=W)
    us = class_box(c, X[0], y3, "UsedService",
                   ["-id: int", "-service: Service", "-technician: Technician", "-price: float",
                    "-quantity: int"], (), width=W)
    usp = class_box(c, X[0], us[3] + 50, "UsedSparePart",
                    ["-id: int", "-sparePart: SparePart", "-price: float", "-quantity: int"], (), width=W)

    edge(c, home, "right", scus, "left", "assoc", ta=at(home, 100), tb=at(scus, 100))
    edge(c, scus, "right", cdao, "left", "assoc", ta=at(scus, 100), tb=at(cdao, 100))
    edge(c, scus, "bottom", rcar, "top", "assoc", ta=0.5, tb=0.5)
    edge(c, rcar, "right", sdao, "left", "assoc", ta=at(rcar, (sdao[1] + sdao[3]) / 2))
    edge(c, rcar, "right", pdao, "left", "assoc", ta=at(rcar, (pdao[1] + pdao[3]) / 2))
    edge(c, rcar, "bottom", stech, "top", "assoc", ta=0.5, tb=0.5)
    edge(c, stech, "right", tdao, "left", "assoc", ta=at(stech, (tdao[1] + tdao[3]) / 2))
    edge(c, stech, "right", rdao, "left", "assoc", ta=at(stech, (rdao[1] + rdao[3]) / 2))
    yr = min(ro[3], rcar[3]) - 60
    edge(c, rcar, "left", ro, "right", "agg", ta=at(rcar, yr), tb=at(ro, yr))   # ReceiveCarFrm chứa RepairOrder
    xo = (ro[0] + ro[2]) / 2
    edge(c, ro, "bottom", us, "top", "agg", ta=0.5, tb=0.5)
    ys = ro[3] - 24
    edge(c, ro, "left", usp, "left", "agg", via=[(ro[0] - 45, ys), (ro[0] - 45, usp[1] + 60)],
         ta=at(ro, ys), tb=at(usp, usp[1] + 60))
    c.text((20, max(rdao[3], usp[3]) + 30), "Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; các lớp *DAO kế "
           "thừa DAO (Hình 5). Thoi rỗng: lớp chứa.", size=23, italic=True)
    return c.save(OUT / "h6-thiet-ke-nhan-xe.png")


# ------------------------------------------------------------------ Câu 5a: gói
def h_goi():
    c = Canvas(1760, 1000)
    package(c, (20, 70, 1200, 900), "garaman", fill=None)
    package(c, (60, 170, 1160, 420), "garaman.view", stereo="boundary",
            items=["CustomerHomeFrm", "BookAppointmentFrm", "CustomerInfoFrm", "SaleHomeFrm",
                   "SearchCustomerFrm", "ReceiveCarFrm", "SelectTechnicianFrm"], cols=2)
    package(c, (60, 560, 580, 860), "garaman.dao", stereo="control",
            items=["DAO", "CustomerDAO", "AppointmentDAO", "ServiceDAO", "SparePartDAO", "TechnicianDAO",
                   "RepairOrderDAO"], cols=2)
    package(c, (700, 560, 1160, 860), "garaman.model", stereo="entity",
            items=["User", "Customer", "Appointment", "Service", "SparePart", "Technician", "RepairOrder",
                   "UsedService", "UsedSparePart"], cols=2)
    package(c, (1320, 230, 1720, 330), "javax.swing", fill=LIGHT)
    package(c, (1320, 600, 1720, 700), "java.sql", fill=LIGHT)

    def dep(pts, at_):
        c.arrow(pts, kind="open", dashed=True)
        c.label(at_, "«import»", size=21, italic=True)

    dep([(320, 420), (320, 560 - 44)], (400, 470))
    dep([(1040, 420), (1040, 560)], (1120, 485))
    dep([(580, 760), (700, 760)], (640, 735))
    dep([(1160, 280), (1320, 280)], (1240, 255))
    dep([(320, 860), (320, 950), (1520, 950), (1520, 700)], (900, 928))
    return c.save(OUT / "h7-goi.png")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    hinh_de27.OUT = OUT
    print(hinh_de27.h_usecase())
    for f in (h_lop_phan_tich, h_gt_dat_lich, h_gt_nhan_xe, h_tk_dat_lich, h_tk_nhan_xe, h_goi):
        print(f())
    print(thiet_ke.h_deploy(OUT))
