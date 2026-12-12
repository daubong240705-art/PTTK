"""Biểu đồ lớp thiết kế cho 2 ca sử dụng, biểu đồ gói, biểu đồ triển khai."""
from __future__ import annotations

from extra import component, node, package
from uml import LIGHT, Canvas, block, class_box, edge, font, group

AP = "+actionPerformed(e: ActionEvent): void"


def at(box, y):
    """Tỉ lệ t trên cạnh trái/phải của box ứng với tung độ y (để nối ngang không bị gấp khúc)."""
    return (y - box[1]) / (box[3] - box[1])


def entity_row(c, x, y, names, title, width=1700):
    """Hàng các lớp thực thể thu gọn (chi tiết ở hình lớp thực thể)."""
    bw, gap = 0, 24
    f = font(24, bold=True)
    widths = [c.text_size(n, f)[0] + 40 for n in names]
    total = sum(widths) + gap * (len(names) - 1)
    box = (x, y, x + max(total + 60, 600), y + 150)
    group(c, box, title, size=24)
    xx = x + 30
    for n, w in zip(names, widths):
        class_box(c, xx, y + 40, n, (), (), width=w, size=22, title_size=24, stereo=None)
        xx += w + gap
    return box


def h_design_datlich(OUT):
    c = Canvas(1760, 1500)
    X = [20, 620, 1220]
    W = 500
    home = class_box(c, X[0], 20, "CustomerHomeFrm",
                     ["-btnBookAppointment: JButton", "-btnSearchService: JButton"],
                     ["+CustomerHomeFrm()", AP], width=W)
    book = class_box(c, X[1], 20, "BookAppointmentFrm",
                     ["-txtDate: JTextField", "-btnCheck: JButton", "-cbxTime: JComboBox", "-btnNext: JButton",
                      "-bookedTimes: List<Date>"],
                     ["+BookAppointmentFrm()", AP], width=W)
    info = class_box(c, X[2], 20, "CustomerInfoFrm",
                     ["-appointmentTime: Date", "-txtFullName: JTextField", "-txtPhone: JTextField",
                      "-txtAddress: JTextField", "-txtEmail: JTextField", "-txtNote: JTextArea",
                      "-btnConfirm: JButton", "-customer: Customer", "-appointment: Appointment"],
                     ["+CustomerInfoFrm(time: Date)", AP], width=W)
    y2 = info[3] + 110
    adao = class_box(c, X[1], y2, "AppointmentDAO", [],
                     ["+AppointmentDAO()", "+getBookedTime(date: Date): List<Date>",
                      "+addAppointment(a: Appointment): boolean"], width=W)
    cdao = class_box(c, X[2], y2, "CustomerDAO", [],
                     ["+CustomerDAO()", "+getCustomerByPhone(phone: String):", "    Customer",
                      "+addCustomer(c: Customer): boolean"], width=W)
    y3 = max(adao[3], cdao[3]) + 120
    dao = class_box(c, X[1], y3, "DAO", ["#con: Connection"], ["+DAO()"], width=W)
    appt = class_box(c, X[0], y3, "Appointment", [], [], width=360, stereo="entity")
    cus = class_box(c, X[2] + 140, y3, "Customer", [], [], width=360, stereo="entity")

    edge(c, home, "right", book, "left", "assoc", ta=at(home, 110), tb=at(book, 110))
    edge(c, book, "right", info, "left", "assoc", ta=at(book, 110), tb=at(info, 110))
    edge(c, book, "bottom", adao, "top", "assoc", ta=0.4, tb=0.4)
    edge(c, info, "bottom", cdao, "top", "assoc", ta=0.6, tb=0.6)
    gy = (info[3] + adao[1]) / 2
    edge(c, info, "bottom", adao, "top", "assoc", ta=0.15, tb=0.85,
         via=[(info[0] + W * 0.15, gy), (adao[0] + W * 0.85, gy)])
    edge(c, adao, "bottom", dao, "top", "gen", ta=0.5, tb=0.5)
    gy2 = (cdao[3] + dao[1]) / 2 - 12
    edge(c, cdao, "bottom", dao, "top", "gen", ta=0.2, tb=0.85,
         via=[(cdao[0] + W * 0.2, gy2), (dao[0] + W * 0.85, gy2)])
    gy3 = (adao[3] + appt[1]) / 2 + 12
    edge(c, adao, "bottom", appt, "top", "dep", ta=0.12, tb=0.5,
         via=[(adao[0] + W * 0.12, gy3), (appt[0] + 180, gy3)])
    edge(c, cdao, "bottom", cus, "top", "dep", ta=0.65, tb=(cdao[0] + W * 0.65 - cus[0]) / 360)
    c.text((20, max(dao[3], appt[3]) + 40),
           "Các lớp *Frm kế thừa JFrame và cài đặt ActionListener. Nét liền mũi tên mở: lớp giao diện gọi lớp DAO;",
           size=23, italic=True)
    c.text((20, max(dao[3], appt[3]) + 72),
           "nét đứt: DAO tạo/trả về đối tượng thực thể; tam giác rỗng: kế thừa lớp DAO (giữ kết nối CSDL).",
           size=23, italic=True)
    return c.save(OUT / "h6-thiet-ke-dat-lich.png")


def h_design_nhanxe(OUT):
    c = Canvas(1760, 2300)
    X = [20, 620, 1220]
    W = 500
    home = class_box(c, X[0], 20, "SaleHomeFrm",
                     ["-user: User", "-btnReceiveCar: JButton", "-btnPayment: JButton"],
                     ["+SaleHomeFrm(u: User)", AP], width=W)
    scus = class_box(c, X[1], 20, "SearchCustomerFrm",
                     ["-user: User", "-txtName: JTextField", "-btnSearch: JButton", "-tblCustomer: JTable",
                      "-btnAddNew: JButton", "-listCustomer: Customer[]"],
                     ["+SearchCustomerFrm(u: User)", AP], width=W)
    cdao = class_box(c, X[2], 20, "CustomerDAO", [],
                     ["+CustomerDAO()", "+searchCustomer(name: String):", "    Customer[]",
                      "+addCustomer(c: Customer): boolean"], width=W)
    y2 = scus[3] + 130
    rcar = class_box(c, X[1], y2, "ReceiveCarFrm",
                     ["-user: User", "-customer: Customer", "-txtLicensePlate: JTextField", "-txtBrand: JTextField",
                      "-txtKey: JTextField", "-btnSearch: JButton", "-tblResult: JTable", "-txtQuantity: JTextField",
                      "-btnAdd: JButton", "-tblSelected: JTable", "-btnSelectTech: JButton",
                      "-usedServices: List<UsedService>", "-usedSpareParts:", "    List<UsedSparePart>"],
                     ["+ReceiveCarFrm(u: User, c: Customer)", AP], width=W)
    acus = class_box(c, X[2], y2 + 60, "AddCustomerFrm",
                     ["-user: User", "-txtFullName: JTextField", "-txtPhone: JTextField", "-txtAddress: JTextField",
                      "-txtEmail: JTextField", "-btnSave: JButton", "-customer: Customer"],
                     ["+AddCustomerFrm(u: User)", AP], width=W)
    sdao = class_box(c, X[0], y2 + 60, "ServiceDAO", [],
                     ["+ServiceDAO()", "+searchService(key: String):", "    Service[]"], width=W)
    pdao = class_box(c, X[0], sdao[3] + 80, "SparePartDAO", [],
                     ["+SparePartDAO()", "+searchSparePart(key: String):", "    SparePart[]"], width=W)
    y3 = rcar[3] + 130
    stech = class_box(c, X[1], y3, "SelectTechnicianFrm",
                      ["-user: User", "-customer: Customer", "-car: Car", "-usedServices: List<UsedService>",
                       "-usedSpareParts:", "    List<UsedSparePart>", "-listTechnician: Technician[]",
                       "-tblAssign: JTable", "-btnConfirm: JButton", "-order: RepairOrder"],
                      ["+SelectTechnicianFrm(u: User,", "    c: Customer, car: Car,", "    ls: List<UsedService>,",
                       "    lp: List<UsedSparePart>)", AP], width=W)
    tdao = class_box(c, X[2], y3 + 40, "TechnicianDAO", [],
                     ["+TechnicianDAO()", "+getAllTechnician(): Technician[]"], width=W)
    rdao = class_box(c, X[2], tdao[3] + 80, "RepairOrderDAO", [],
                     ["+RepairOrderDAO()", "+addRepairOrder(o: RepairOrder):", "    boolean"], width=W)

    edge(c, home, "right", scus, "left", "assoc", ta=at(home, 110), tb=at(scus, 110))
    edge(c, scus, "right", cdao, "left", "assoc", ta=at(scus, 110), tb=at(cdao, 110))
    edge(c, scus, "bottom", rcar, "top", "assoc", ta=0.35, tb=0.35)
    gy = (scus[3] + rcar[1]) / 2
    edge(c, scus, "bottom", acus, "top", "assoc", ta=0.8, tb=0.2,
         via=[(scus[0] + W * 0.8, gy), (acus[0] + W * 0.2, gy)])
    edge(c, acus, "top", cdao, "bottom", "assoc", ta=0.6, tb=0.6)
    edge(c, acus, "left", rcar, "right", "assoc", ta=0.6, tb=(acus[1] + (acus[3] - acus[1]) * 0.6 - rcar[1]) / (rcar[3] - rcar[1]))
    yr = (sdao[1] + sdao[3]) / 2
    edge(c, rcar, "left", sdao, "right", "assoc", ta=(yr - rcar[1]) / (rcar[3] - rcar[1]))
    yp = (pdao[1] + pdao[3]) / 2
    edge(c, rcar, "left", pdao, "right", "assoc", ta=(yp - rcar[1]) / (rcar[3] - rcar[1]))
    edge(c, rcar, "bottom", stech, "top", "assoc", ta=0.35, tb=0.35)
    yt = (tdao[1] + tdao[3]) / 2
    edge(c, stech, "right", tdao, "left", "assoc", ta=(yt - stech[1]) / (stech[3] - stech[1]))
    yo = (rdao[1] + rdao[3]) / 2
    edge(c, stech, "right", rdao, "left", "assoc", ta=(yo - stech[1]) / (stech[3] - stech[1]))

    ents = ["User", "Customer", "Car", "Service", "SparePart", "Technician", "RepairOrder", "UsedService",
            "UsedSparePart"]
    yb = max(stech[3], rdao[3]) + 80
    f = font(23, bold=True)
    xx = 50
    group(c, (20, yb, 1720, yb + 150), "Lớp thực thể dùng trong ca sử dụng (chi tiết ở Hình 6)", size=24)
    row_y = yb + 50
    for n in ents:
        w = c.text_size(n, f)[0] + 34
        if xx + w > 1700:
            xx = 50
            row_y += 70
        class_box(c, xx, row_y, n, (), (), width=w, size=21, title_size=23)
        xx += w + 22
    c.text((20, yb + 180), "Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; các lớp *DAO kế thừa lớp DAO "
           "(như Hình 7).", size=23, italic=True)
    c.text((20, yb + 212), "Quan hệ giữa lớp giao diện và lớp thực thể thể hiện qua thuộc tính có kiểu lớp thực thể.",
           size=23, italic=True)
    return c.save(OUT / "h7-thiet-ke-nhan-xe.png")


def h_package(OUT):
    c = Canvas(1760, 1300)
    package(c, (20, 70, 1200, 1150), "garaman", fill=None)
    package(c, (60, 170, 1160, 560), "garaman.view", stereo="boundary")
    package(c, (90, 280, 600, 530), "view.customer",
            ["CustomerHomeFrm", "BookAppointmentFrm", "CustomerInfoFrm"], fill=LIGHT)
    package(c, (630, 280, 1130, 530), "view.sale",
            ["SaleHomeFrm", "SearchCustomerFrm", "AddCustomerFrm", "ReceiveCarFrm", "SelectTechnicianFrm"],
            fill=LIGHT)
    package(c, (60, 700, 580, 1100), "garaman.dao", stereo="control",
            items=["DAO", "CustomerDAO", "AppointmentDAO", "ServiceDAO", "SparePartDAO", "TechnicianDAO",
                   "RepairOrderDAO"])
    package(c, (700, 700, 1160, 1100), "garaman.model", stereo="entity",
            items=["User", "Customer", "Car", "Appointment", "Service", "SparePart", "Technician",
                   "RepairOrder", "UsedService", "UsedSparePart"], cols=2)
    package(c, (1320, 230, 1720, 330), "javax.swing", fill=LIGHT)
    package(c, (1320, 800, 1720, 900), "java.sql", fill=LIGHT)

    def dep(pts, at):
        c.arrow(pts, kind="open", dashed=True)
        c.label(at, "«import»", size=21, italic=True)

    dep([(320, 560), (320, 700 - 44)], (400, 610))             # view -> dao (tới tab)
    dep([(1040, 560), (1040, 700)], (1120, 625))                # view -> model
    dep([(580, 900), (700, 900)], (640, 875))                   # dao -> model
    dep([(1160, 280), (1320, 280)], (1240, 255))                # view -> javax.swing
    dep([(320, 1100), (320, 1200), (1520, 1200), (1520, 900)], (900, 1178))  # dao -> java.sql
    return c.save(OUT / "h9-goi.png")


def h_deploy(OUT):
    c = Canvas(1760, 1250)
    # tầng client
    c.text((20, 10), "Tầng trình diễn (Client)", size=26, bold=True)
    c.text((640, 10), "Tầng nghiệp vụ (J2EE Application Server)", size=26, bold=True)
    c.text((1330, 10), "Tầng dữ liệu", size=26, bold=True)
    pc1 = node(c, (20, 110, 480, 400), "PC khách hàng", stereo="device")
    component(c, (50, 220, 440, 370), "Trình duyệt web\n(HTML / JS)", stereo="execution env", size=21)
    pc2 = node(c, (20, 560, 480, 850), "PC nhân viên bán hàng", stereo="device")
    component(c, (50, 670, 440, 820), "Trình duyệt web\n(HTML / JS)", stereo="execution env", size=21)

    app = node(c, (600, 110, 1220, 1130), "Máy chủ ứng dụng", stereo="device")
    c.text((910, 190), "(GlassFish / WildFly – Java EE)", size=22, italic=True, anchor="mt")
    group(c, (630, 270, 1190, 610), "Web Container", size=23)
    component(c, (660, 310, 1160, 440), "JSP / Servlet\n(garaman.view: các trang *Frm)", size=21)
    component(c, (660, 460, 1160, 590), "Controller Servlet\n(nhận request, điều hướng)", size=21)
    group(c, (630, 660, 1190, 1000), "EJB Container", size=23)
    component(c, (660, 700, 1160, 830), "Session Bean / DAO\n(garaman.dao)", size=21)
    component(c, (660, 850, 1160, 980), "Entity / JPA\n(garaman.model)", size=21)
    block(c, (660, 1030, 1160, 1100), "«artifact» garaman.ear", size=22, bold=False, fill=LIGHT, radius=0, width=2)

    db = node(c, (1330, 300, 1720, 760), "Máy chủ CSDL", stereo="device")
    component(c, (1355, 420, 1695, 560), "MySQL Server\n8.x", stereo="DBMS", size=21)
    block(c, (1355, 600, 1695, 720), "«artifact»\ngaraman_db (tbl...)", size=21, bold=False, fill=LIGHT, radius=0, width=2)

    def wire(pts, label, at):
        c.line(pts, width=3)
        c.label(at, label, size=22, bold=True)

    wire([(480, 280), (600, 280)], "HTTP/HTTPS", (540, 250))
    wire([(480, 720), (600, 720)], "HTTP/HTTPS", (540, 690))
    wire([(1220, 520), (1330, 520)], "JDBC\nTCP/IP", (1275, 470))
    c.arrow([(910, 590), (910, 700)], kind="open", dashed=True)
    c.label((990, 645), "gọi", size=21, italic=True)
    return c.save(OUT / "h10-trien-khai.png")
