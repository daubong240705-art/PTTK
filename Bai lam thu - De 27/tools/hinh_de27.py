"""Vẽ toàn bộ hình cho bài làm thử Đề 27 (GaraMan). Chạy: python -X utf8 hinh_de27.py <thư_mục_ra> [tên_hình...]"""
from __future__ import annotations

import sys
from pathlib import Path

from extra import actor_c, component, ctr, link, msgs, node, obj, package
from kit import ent
from uml import (Canvas, LIGHT, actor, boundary, class_box, edge, ellipse_point, font, relation, uc_rel,
                 usecase)

OUT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")


# =============================================================== Câu 1a: use case
def h_usecase():
    c = Canvas(1760, 1150)
    boundary(c, (300, 20, 1730, 1090), "Hệ thống GaraMan")
    kh = actor(c, 130, 150, "Khách hàng")
    nv = actor(c, 130, 640, "NV bán hàng")
    W, H = 380, 104
    # cột 1: use case chính
    datlich = (560, 200)
    nhanxe = (560, 700)
    # cột 2: use case được include
    chongio = (1080, 110)
    nhaptt = (1080, 290)
    dangnhap = (1080, 470)
    timkh = (1080, 630)
    timdv = (1080, 800)
    chonkt = (1080, 970)
    themkh = (1500, 630)

    c.line([(175, 200), (datlich[0] - W / 2 + 4, datlich[1])], width=3)
    c.line([(175, 690), (nhanxe[0] - W / 2 + 4, nhanxe[1])], width=3)
    B = {}
    for k, (p, t) in {"dl": (datlich, "Đặt lịch hẹn\ntrực tuyến"), "nx": (nhanxe, "Nhận xe vào sửa"),
                      "cg": (chongio, "Chọn ngày giờ hẹn"), "tt": (nhaptt, "Nhập thông tin\nkhách hàng"),
                      "dn": (dangnhap, "Đăng nhập"), "tk": (timkh, "Tìm khách hàng\ntheo tên"),
                      "td": (timdv, "Tìm dịch vụ /\nphụ tùng theo tên"), "ck": (chonkt, "Chọn NV kỹ thuật\nphục vụ"),
                      "th": (themkh, "Thêm khách\nhàng mới")}.items():
        w = 330 if k == "th" else W
        B[k] = usecase(c, p[0], p[1], t, w=w, h=H, size=25, bold=k in ("dl", "nx"))
    uc_rel(c, B["dl"], B["cg"], "include", 0.55)
    uc_rel(c, B["dl"], B["tt"], "include", 0.55)
    for k, pos in (("dn", 0.62), ("tk", 0.55), ("td", 0.55), ("ck", 0.62)):
        uc_rel(c, B["nx"], B[k], "include", pos)
    uc_rel(c, B["th"], B["tk"], "extend", 0.5)
    return c.save(OUT / "h1-usecase.png")


# =============================================================== bố cục chung 3 cột cho lớp thực thể / ERD
COLX = [20, 640, 1260]
COLW = 440


def layout_entities(draw, rows_gap=110):
    """draw(key, x, y) -> box. Trả về dict box theo key. Bố cục 5 hàng x 3 cột."""
    grid = [
        ["appt", "cus", "tech"],
        ["car", "ro", "us"],
        ["bill", "usp", "svc"],
        ["user", "sp", "isp"],
        [None, "sup", "ib"],
    ]
    boxes = {}
    y = 30
    for row in grid:
        bottom = y
        for col, key in enumerate(row):
            if key:
                boxes[key] = draw(key, COLX[col], y)
                bottom = max(bottom, boxes[key][3])
        y = bottom + rows_gap
    return boxes


def connect_entities(c, B, style):
    """style='class': đường liên kết UML có bội số; style='erd': chân chim."""
    gap01 = (COLX[0] + COLW + COLX[1]) / 2  # khe giữa cột 0 và 1
    gap12 = (COLX[1] + COLW + COLX[2]) / 2

    def mid_y(b, t=0.5):
        return b[1] + (b[3] - b[1]) * t

    def hline(a, b, ta=0.5, tb=None):
        y = mid_y(a, ta) if tb is None else None
        return y

    # danh sách (a, b, mult_a, mult_b, path)
    rels = []
    # Appointment *--1 Customer (ngang hàng 1)
    y = min(mid_y(B["appt"]), mid_y(B["cus"]))
    rels.append(("appt", "cus", "*", "1", [(B["appt"][2], y), (B["cus"][0], y)]))
    # Customer 1--* Car : từ đáy Customer, xuống khe, sang trái vào đỉnh Car
    yk = (B["cus"][3] + B["car"][1]) / 2
    xc = B["cus"][0] + 70
    xcar = (B["car"][0] + B["car"][2]) / 2
    rels.append(("cus", "car", "1", "*", [(xc, B["cus"][3]), (xc, yk), (xcar, yk), (xcar, B["car"][1])]))
    # Customer 1--* RepairOrder (dọc cột 1)
    xm = B["ro"][0] + COLW * 0.6
    rels.append(("cus", "ro", "1", "*", [(xm, B["cus"][3]), (xm, B["ro"][1])]))
    # Car 1--* RepairOrder (ngang hàng 2)
    y = mid_y(B["ro"], 0.3)
    rels.append(("car", "ro", "1", "*", [(B["car"][2], y), (B["ro"][0], y)]))
    # Technician 1--* UsedService (dọc cột 2)
    xt = (B["tech"][0] + B["tech"][2]) / 2
    rels.append(("tech", "us", "1", "*", [(xt, B["tech"][3]), (xt, B["us"][1])]))
    # RepairOrder 1--* UsedService (ngang hàng 2)
    y = mid_y(B["us"], 0.4)
    rels.append(("ro", "us", "1", "*", [(B["ro"][2], y), (B["us"][0], y)]))
    # UsedService *--1 Service (dọc cột 2)
    rels.append(("us", "svc", "*", "1", [(xt, B["us"][3]), (xt, B["svc"][1])]))
    # RepairOrder 1--* UsedSparePart (dọc cột 1)
    xr = (B["ro"][0] + B["ro"][2]) / 2
    rels.append(("ro", "usp", "1", "*", [(xr, B["ro"][3]), (xr, B["usp"][1])]))
    # UsedSparePart *--1 SparePart (dọc cột 1)
    rels.append(("usp", "sp", "*", "1", [(xr, B["usp"][3]), (xr, B["sp"][1])]))
    # Bill 0..1--1 RepairOrder : Bill phải -> khe 01 -> lên -> RepairOrder trái
    yb = mid_y(B["bill"], 0.35)
    yr = mid_y(B["ro"], 0.65)
    rels.append(("bill", "ro", "0..1", "1", [(B["bill"][2], yb), (gap01 - 25, yb), (gap01 - 25, yr), (B["ro"][0], yr)]))
    # User 1--* Bill (dọc cột 0)
    x0 = (B["user"][0] + B["user"][2]) / 2
    rels.append(("user", "bill", "1", "*", [(x0, B["user"][1]), (x0, B["bill"][3])]))
    # User 1--* RepairOrder : User phải -> khe 01 -> lên -> RepairOrder trái (thấp hơn)
    yu = mid_y(B["user"], 0.3)
    yr2 = mid_y(B["ro"], 0.92)
    rels.append(("user", "ro", "1", "*", [(B["user"][2], yu), (gap01 + 30, yu), (gap01 + 30, yr2), (B["ro"][0], yr2)]))
    # SparePart 1--* ImportedSparePart (ngang hàng 4)
    y = mid_y(B["isp"], 0.5)
    rels.append(("sp", "isp", "1", "*", [(B["sp"][2], y), (B["isp"][0], y)]))
    # ImportBill 1--* ImportedSparePart (dọc cột 2)
    xi = (B["isp"][0] + B["isp"][2]) / 2
    rels.append(("ib", "isp", "1", "*", [(xi, B["ib"][1]), (xi, B["isp"][3])]))
    # Supplier 1--* ImportBill (ngang hàng 5)
    y = mid_y(B["ib"], 0.5)
    rels.append(("sup", "ib", "1", "*", [(B["sup"][2], y), (B["ib"][0], y)]))
    # User 1--* ImportBill : đáy User -> xuống dưới hàng 5 -> sang phải -> đáy ImportBill
    yl = max(B["sup"][3], B["ib"][3]) + 60
    xu = x0
    xib = B["ib"][0] + 120
    rels.append(("user", "ib", "1", "*", [(xu, B["user"][3]), (xu, yl), (xib, yl), (xib, B["ib"][3])]))

    for a, b, ma, mb, pts in rels:
        if style == "erd":
            ea = "one" if ma in ("1",) else ("zero_one" if ma == "0..1" else "zero_many")
            eb = "one" if mb in ("1",) else ("zero_one" if mb == "0..1" else "zero_many")
            relation(c, pts, ea, eb)
        else:
            c.line(pts, width=3)
            for m, p, q in ((ma, pts[0], pts[1]), (mb, pts[-1], pts[-2])):
                dx, dy = q[0] - p[0], q[1] - p[1]
                n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
                ux, uy = dx / n, dy / n
                c.label((p[0] + ux * 28 - uy * 24, p[1] + uy * 28 + ux * 24), m, size=24, bg=False, bold=True)


# --------------------------------------------------------------- dữ liệu lớp
ANALYSIS = {
    "appt": ("Appointment", ["-appointmentTime", "-createdTime", "-status", "-note"]),
    "cus": ("Customer", ["-fullName", "-phone", "-address", "-email", "-note"]),
    "tech": ("Technician", ["-fullName", "-phone", "-specialty"]),
    "car": ("Car", ["-licensePlate", "-brand", "-model", "-note"]),
    "ro": ("RepairOrder", ["-receiveDate", "-status", "-note"]),
    "us": ("UsedService", ["-price", "-quantity"]),
    "bill": ("Bill", ["-paymentDate", "-totalAmount", "-paymentType", "-note"]),
    "usp": ("UsedSparePart", ["-price", "-quantity"]),
    "svc": ("Service", ["-name", "-price", "-description"]),
    "user": ("User", ["-username", "-password", "-fullName", "-position", "-phone"]),
    "sp": ("SparePart", ["-name", "-unit", "-price", "-quantity", "-description"]),
    "isp": ("ImportedSparePart", ["-price", "-quantity"]),
    "sup": ("Supplier", ["-name", "-address", "-phone", "-email"]),
    "ib": ("ImportBill", ["-importDate", "-totalAmount", "-note"]),
}

DESIGN = {
    "appt": ("Appointment", ["-id: int", "-appointmentTime: Date", "-createdTime: Date", "-status: String",
                             "-note: String", "-customer: Customer"]),
    "cus": ("Customer", ["-id: int", "-fullName: String", "-phone: String", "-address: String", "-email: String",
                         "-note: String"]),
    "tech": ("Technician", ["-id: int", "-fullName: String", "-phone: String", "-specialty: String"]),
    "car": ("Car", ["-id: int", "-licensePlate: String", "-brand: String", "-model: String", "-note: String",
                    "-owner: Customer"]),
    "ro": ("RepairOrder", ["-id: int", "-receiveDate: Date", "-status: String", "-note: String",
                           "-customer: Customer", "-car: Car", "-saleStaff: User",
                           "-usedServices: UsedService[]", "-usedSpareParts: UsedSparePart[]"]),
    "us": ("UsedService", ["-id: int", "-service: Service", "-technician: Technician", "-price: float",
                           "-quantity: int"]),
    "bill": ("Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float", "-paymentType: String",
                      "-note: String", "-repairOrder: RepairOrder", "-cashier: User"]),
    "usp": ("UsedSparePart", ["-id: int", "-sparePart: SparePart", "-price: float", "-quantity: int"]),
    "svc": ("Service", ["-id: int", "-name: String", "-price: float", "-description: String"]),
    "user": ("User", ["-id: int", "-username: String", "-password: String", "-fullName: String",
                      "-position: String", "-phone: String"]),
    "sp": ("SparePart", ["-id: int", "-name: String", "-unit: String", "-price: float", "-quantity: int",
                         "-description: String"]),
    "isp": ("ImportedSparePart", ["-id: int", "-sparePart: SparePart", "-price: float", "-quantity: int"]),
    "sup": ("Supplier", ["-id: int", "-name: String", "-address: String", "-phone: String", "-email: String"]),
    "ib": ("ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-note: String",
                          "-supplier: Supplier", "-staff: User", "-items: ImportedSparePart[]"]),
}

TABLES = {
    "appt": ("tblAppointment", [("PK", "id", "INT"), ("", "appointmentTime", "DATETIME"), ("", "createdTime", "DATETIME"),
                                ("", "status", "VARCHAR(20)"), ("", "note", "VARCHAR(255)"), ("FK", "customerId", "INT")]),
    "cus": ("tblCustomer", [("PK", "id", "INT"), ("", "fullName", "VARCHAR(100)"), ("UQ", "phone", "VARCHAR(15)"),
                            ("", "address", "VARCHAR(255)"), ("", "email", "VARCHAR(100)"), ("", "note", "VARCHAR(255)")]),
    "tech": ("tblTechnician", [("PK", "id", "INT"), ("", "fullName", "VARCHAR(100)"), ("", "phone", "VARCHAR(15)"),
                               ("", "specialty", "VARCHAR(100)")]),
    "car": ("tblCar", [("PK", "id", "INT"), ("UQ", "licensePlate", "VARCHAR(20)"), ("", "brand", "VARCHAR(50)"),
                       ("", "model", "VARCHAR(50)"), ("", "note", "VARCHAR(255)"), ("FK", "customerId", "INT")]),
    "ro": ("tblRepairOrder", [("PK", "id", "INT"), ("", "receiveDate", "DATETIME"), ("", "status", "VARCHAR(20)"),
                              ("", "note", "VARCHAR(255)"), ("FK", "customerId", "INT"), ("FK", "carId", "INT"),
                              ("FK", "userId", "INT")]),
    "us": ("tblUsedService", [("PK", "id", "INT"), ("", "price", "FLOAT"), ("", "quantity", "INT"),
                              ("FK", "repairOrderId", "INT"), ("FK", "serviceId", "INT"), ("FK", "technicianId", "INT")]),
    "bill": ("tblBill", [("PK", "id", "INT"), ("", "paymentDate", "DATETIME"), ("", "totalAmount", "FLOAT"),
                         ("", "paymentType", "VARCHAR(20)"), ("", "note", "VARCHAR(255)"),
                         ("FK", "repairOrderId", "INT"), ("FK", "userId", "INT")]),
    "usp": ("tblUsedSparePart", [("PK", "id", "INT"), ("", "price", "FLOAT"), ("", "quantity", "INT"),
                                 ("FK", "repairOrderId", "INT"), ("FK", "sparePartId", "INT")]),
    "svc": ("tblService", [("PK", "id", "INT"), ("", "name", "VARCHAR(100)"), ("", "price", "FLOAT"),
                           ("", "description", "VARCHAR(255)")]),
    "user": ("tblUser", [("PK", "id", "INT"), ("UQ", "username", "VARCHAR(50)"), ("", "password", "VARCHAR(100)"),
                         ("", "fullName", "VARCHAR(100)"), ("", "position", "VARCHAR(30)"), ("", "phone", "VARCHAR(15)")]),
    "sp": ("tblSparePart", [("PK", "id", "INT"), ("", "name", "VARCHAR(100)"), ("", "unit", "VARCHAR(20)"),
                            ("", "price", "FLOAT"), ("", "quantity", "INT"), ("", "description", "VARCHAR(255)")]),
    "isp": ("tblImportedSparePart", [("PK", "id", "INT"), ("", "price", "FLOAT"), ("", "quantity", "INT"),
                                     ("FK", "importBillId", "INT"), ("FK", "sparePartId", "INT")]),
    "sup": ("tblSupplier", [("PK", "id", "INT"), ("", "name", "VARCHAR(100)"), ("", "address", "VARCHAR(255)"),
                            ("", "phone", "VARCHAR(15)"), ("", "email", "VARCHAR(100)")]),
    "ib": ("tblImportBill", [("PK", "id", "INT"), ("", "importDate", "DATETIME"), ("", "totalAmount", "FLOAT"),
                             ("", "note", "VARCHAR(255)"), ("FK", "supplierId", "INT"), ("FK", "userId", "INT")]),
}


def h_class_analysis():
    c = Canvas(1760, 2200)
    B = layout_entities(lambda k, x, y: class_box(c, x, y, ANALYSIS[k][0], ANALYSIS[k][1], (), width=COLW,
                                                  size=24, title_size=27))
    connect_entities(c, B, "class")
    return c.save(OUT / "h2-lop-phan-tich.png")


def h_class_design():
    c = Canvas(1760, 2600)
    B = layout_entities(lambda k, x, y: class_box(c, x, y, DESIGN[k][0], DESIGN[k][1], (), width=COLW,
                                                  size=23, title_size=27))
    # thiết kế: quan hệ chuyển thành quan hệ thành phần/kết tập (thoi rỗng ở lớp chứa)
    gap01 = (COLX[0] + COLW + COLX[1]) / 2

    def my(b, t=0.5):
        return b[1] + (b[3] - b[1]) * t

    def agg(container, part, pts):
        # pts đi từ part -> container; thoi rỗng đặt ở đầu container
        c.line(pts, width=3)
        c.head(pts[-2], pts[-1], "diamond")

    y = my(B["appt"], 0.45)
    agg("appt", "cus", [(B["cus"][0], y), (B["appt"][2], y)])
    yk = (B["cus"][3] + B["car"][1]) / 2
    xc = B["cus"][0] + 70
    xcar = (B["car"][0] + B["car"][2]) / 2
    agg("car", "cus", [(xc, B["cus"][3]), (xc, yk), (xcar, yk), (xcar, B["car"][1])])
    xm = B["ro"][0] + COLW * 0.6
    agg("ro", "cus", [(xm, B["cus"][3]), (xm, B["ro"][1])])
    y = my(B["ro"], 0.3)
    agg("ro", "car", [(B["car"][2], y), (B["ro"][0], y)])
    xt = (B["tech"][0] + B["tech"][2]) / 2
    agg("us", "tech", [(xt, B["tech"][3]), (xt, B["us"][1])])
    y = my(B["us"], 0.4)
    agg("ro", "us", [(B["us"][0], y), (B["ro"][2], y)])
    agg("us", "svc", [(xt, B["svc"][1]), (xt, B["us"][3])])
    xr = (B["ro"][0] + B["ro"][2]) / 2
    agg("ro", "usp", [(xr, B["usp"][1]), (xr, B["ro"][3])])
    agg("usp", "sp", [(xr, B["sp"][1]), (xr, B["usp"][3])])
    yb = my(B["bill"], 0.35)
    yr = my(B["ro"], 0.65)
    agg("bill", "ro", [(B["ro"][0], yr), (gap01 - 25, yr), (gap01 - 25, yb), (B["bill"][2], yb)])
    x0 = (B["user"][0] + B["user"][2]) / 2
    agg("bill", "user", [(x0, B["user"][1]), (x0, B["bill"][3])])
    yu = my(B["user"], 0.3)
    yr2 = my(B["ro"], 0.92)
    agg("ro", "user", [(B["user"][2], yu), (gap01 + 30, yu), (gap01 + 30, yr2), (B["ro"][0], yr2)])
    y = my(B["isp"], 0.5)
    agg("isp", "sp", [(B["sp"][2], y), (B["isp"][0], y)])
    xi = (B["isp"][0] + B["isp"][2]) / 2
    agg("ib", "isp", [(xi, B["isp"][3]), (xi, B["ib"][1])])
    y = my(B["ib"], 0.5)
    agg("ib", "sup", [(B["sup"][2], y), (B["ib"][0], y)])
    yl = max(B["sup"][3], B["ib"][3]) + 60
    xib = B["ib"][0] + 120
    agg("ib", "user", [(x0, B["user"][3]), (x0, yl), (xib, yl), (xib, B["ib"][3])])
    c.text((20, yl + 50), "Thoi rỗng đặt ở lớp chứa: lớp chứa có thuộc tính kiểu lớp được chứa (hoặc mảng các đối tượng đó).",
           size=24, italic=True)
    return c.save(OUT / "h5-lop-thuc-the-thiet-ke.png")


def h_erd():
    c = Canvas(1760, 2400)
    B = layout_entities(lambda k, x, y: ent(c, x, y, TABLES[k][0], TABLES[k][1], width=COLW), rows_gap=120)
    connect_entities(c, B, "erd")
    return c.save(OUT / "h8-csdl.png")


# =============================================================== Câu 3a: biểu đồ giao tiếp
def h_comm_datlich():
    c = Canvas(1760, 1250)
    c.text((20, 10), "sd Đặt lịch hẹn trực tuyến", size=26, bold=True)
    kh = actor_c(c, 120, 520, "Khách hàng")
    home = obj(c, 640, 150, ":CustomerHomeFrm")
    book = obj(c, 640, 520, ":BookAppointmentFrm")
    info = obj(c, 640, 890, ":CustomerInfoFrm")
    adao = obj(c, 1380, 520, ":AppointmentDAO")
    cdao = obj(c, 1380, 890, ":CustomerDAO")
    cus = obj(c, 420, 1160, ":Customer")
    appt = obj(c, 900, 1160, ":Appointment")

    p = link(c, kh, home)
    msgs(c, p, [("1: chọn menu Đặt lịch hẹn", True)], t=0.45, off=(-10, -46))
    p = link(c, kh, book)
    msgs(c, p, [("3: chọn ngày", True), ("6: chọn giờ, click Tiếp tục", True)], t=0.5, off=(0, -50))
    p = link(c, kh, info)
    msgs(c, p, [("8: nhập thông tin cá nhân,\n    click Xác nhận", True), ("14: thông báo đặt lịch thành công", False)],
         t=0.55, off=(-40, 70))
    p = link(c, home, book)
    msgs(c, p, [("2: BookAppointmentFrm()", True)], off=(180, 0))
    p = link(c, book, info)
    msgs(c, p, [("7: CustomerInfoFrm(time)", True)], off=(170, 0))
    p = link(c, book, adao)
    msgs(c, p, [("4: getBookedTime(date)", True), ("5: trả về các giờ đã kín", False)], off=(0, -44))
    p = link(c, info, cdao)
    msgs(c, p, [("11: getCustomerByPhone(phone)", True), ("12: [chưa có] addCustomer(c)", True)], off=(0, -46))
    p = link(c, info, adao)
    msgs(c, p, [("13: addAppointment(a)", True)], t=0.62, off=(40, 30))
    p = link(c, info, cus)
    msgs(c, p, [("9: Customer()", True)], off=(-120, -10))
    p = link(c, info, appt)
    msgs(c, p, [("10: Appointment()", True)], off=(150, -10))
    return c.save(OUT / "h3a-giao-tiep-dat-lich.png")


import comm_nx


def h_comm_nhanxe_a():
    return comm_nx.h_comm_nhanxe_a(OUT)


def h_comm_nhanxe_b():
    return comm_nx.h_comm_nhanxe_b(OUT)


import thiet_ke


def h_design_datlich():
    return thiet_ke.h_design_datlich(OUT)


def h_design_nhanxe():
    return thiet_ke.h_design_nhanxe(OUT)


def h_package():
    return thiet_ke.h_package(OUT)


def h_deploy():
    return thiet_ke.h_deploy(OUT)


ALL = {f.__name__: f for f in (h_usecase, h_class_analysis, h_class_design, h_erd, h_comm_datlich,
                                h_comm_nhanxe_a, h_comm_nhanxe_b, h_design_datlich,
                                h_design_nhanxe, h_package, h_deploy)}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    names = sys.argv[2:] or list(ALL)
    for n in names:
        print(ALL[n]())
