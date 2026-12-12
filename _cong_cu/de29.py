"""Đề 29 – GaraMan: khách hàng đặt lịch hẹn trực tuyến; NV quản lí thống kê dịch vụ/phụ tùng theo doanh thu.

Đặt lịch hẹn giống hệt Đề 27 nên dùng lại hình giao tiếp và thiết kế đặt lịch của Đề 27.
"""
import shutil
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
DE27 = ROOT.parent / "Bai lam thu - De 27" / "hinh"
shutil.copy(DE27 / "h3-giao-tiep-dat-lich.png", H / "h3-giao-tiep-1.png")
shutil.copy(DE27 / "h5-thiet-ke-dat-lich.png", H / "h5-thiet-ke-1.png")

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "GaraMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV quản lí", 640)],
    mains=[("dat", "Đặt lịch hẹn\ntrực tuyến", "kh", 200),
           ("tk", "Thống kê DV/PT\ntheo doanh thu", "nv", 700)],
    subs=[("ngay", "Chọn ngày giờ", "dat", 120), ("info", "Nhập thông tin\ncá nhân", "dat", 280),
          ("dn", "Đăng nhập", "tk", 500), ("tg", "Chọn khoảng thời\ngian thống kê", "tk", 680),
          ("lan", "Xem các lần\ndùng DV/PT", "tk", 880, "extend")],
    extends=[("hd", "Xem hóa đơn\ntương ứng", "lan")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 1, "Customer", ["-fullName", "-phone", "-address", "-email"]),
     ("appt", 0, 2, "Appointment", ["-appointmentTime", "-status", "-note"]),
     ("bill", 0, 0, "Bill", ["-paymentDate", "-totalAmount", "-paymentType"]),
     ("user", 1, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("ro", 1, 1, "RepairOrder", ["-receiveDate", "-licensePlate", "-carModel", "-status"]),
     ("us", 1, 2, "UsedService", ["-price", "-quantity"]),
     ("sp", 2, 0, "SparePart", ["-name", "-unit", "-price", "-quantity"]),
     ("usp", 2, 1, "UsedSparePart", ["-price", "-quantity"]),
     ("svc", 2, 2, "Service", ["-name", "-price", "-description"])],
    [("cus", "ro", "1", "*"), ("cus", "appt", "1", "*"),
     ("bill", "ro", "0..1", "1", {"sides": ("right", "left"), "ta": 0.75, "tb": 0.2}),
     ("user", "ro", "1", "*"), ("ro", "us", "1", "*"),
     ("ro", "usp", "1", "*"), ("sp", "usp", "1", "*"), ("svc", "us", "1", "*")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Thống kê dịch vụ theo doanh thu", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("sel", ":SelectStatFrm", 400), ("ss", ":ServiceStatFrm", 720),
            ("su", ":ServiceUsageFrm", 1040), ("bd", ":BillDetailFrm", 1340)],
     daos=[("ssd", ":ServiceStatDAO", 720), ("rod", ":RepairOrderDAO", 1040), ("bdao", ":BillDAO", 1340)],
     amsgs={"home": [("1: chọn menu Xem báo cáo", True)],
            "sel": [("3: chọn TK dịch vụ theo doanh thu", True)],
            "ss": [("5: chọn ngày bắt đầu, kết thúc,\nclick Thống kê", True), ("7: click một dịch vụ", True)],
            "su": [("10: click một lần dùng", True)],
            "bd": [("13: hiện hóa đơn tương ứng", False)]},
     fmsgs=[("home", "sel", [("2: SelectStatFrm(u)", True)]), ("sel", "ss", [("4: ServiceStatFrm(u)", True)]),
            ("ss", "su", [("8: ServiceUsageFrm(u, ss, start, end)", True)]),
            ("su", "bd", [("11: BillDetailFrm(u, ro)", True)])],
     dmsgs=[("ss", "ssd", [("6: getServiceStat(start, end)", True)]),
            ("su", "rod", [("9: getRepairOrderOfService(\nss, start, end)", True)]),
            ("bd", "bdao", [("12: getBillOfRepairOrder(ro)", True)])],
     note="Thống kê phụ tùng làm tương tự: SparePartStatFrm, SparePartStatDAO, getRepairOrderOfSparePart(...).")

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnReport: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("sel", "SelectStatFrm", ["-btnServiceStat: JButton", "-btnSparePartStat: JButton"],
                  ["+SelectStatFrm(u: User)", AP]),
                 ("ss", "ServiceStatFrm", ["-txtStart: JTextField", "-txtEnd: JTextField", "-btnStat: JButton",
                                           "-tblStat: JTable", "-list: ServiceStat[]"],
                  ["+ServiceStatFrm(u: User)", AP]),
                 ("su", "ServiceUsageFrm", ["-stat: ServiceStat", "-tblUsage: JTable", "-list: RepairOrder[]"],
                  ["+ServiceUsageFrm(u: User,", "    ss: ServiceStat, start: Date,", "    end: Date)", AP]),
                 ("bd", "BillDetailFrm", ["-bill: Bill", "-tblItem: JTable"],
                  ["+BillDetailFrm(u: User,", "    ro: RepairOrder)"])],
          daos=[("ssd", "ServiceStatDAO", ["+getServiceStat(start: Date,", "    end: Date): ServiceStat[]"], "ss"),
                ("rod", "RepairOrderDAO", ["+getRepairOrderOfService(", "    s: Service, start: Date,",
                                           "    end: Date): RepairOrder[]"], "su"),
                ("bdao", "BillDAO", ["+getBillOfRepairOrder(", "    ro: RepairOrder): Bill"], "bd")],
          ents=[("sst", "ServiceStat", ["-totalQuantity: int", "-totalRevenue: float"]),
                ("svc", "Service", ["-id: int", "-name: String", "-price: float"]),
                ("us", "UsedService", ["-id: int", "-service: Service", "-price: float", "-quantity: int"]),
                ("ro", "RepairOrder", ["-id: int", "-receiveDate: Date", "-licensePlate: String",
                                       "-customer: Customer", "-services: UsedService[]"]),
                ("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float",
                                  "-repairOrder: RepairOrder"])],
          ent_rels=[("sst", "svc", "gen"), ("us", "svc"), ("ro", "us"), ("bill", "ro")],
          note="ServiceStat kế thừa Service, chứa số liệu thống kê (không lưu bảng riêng); phụ tùng có SparePartStat "
               "tương tự. Thoi rỗng ở lớp chứa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "garaman",
                ["CustomerHomeFrm", "BookAppointmentFrm", "CustomerInfoFrm", "ManagerHomeFrm", "SelectStatFrm",
                 "ServiceStatFrm", "ServiceUsageFrm", "BillDetailFrm"],
                ["DAO", "AppointmentDAO", "CustomerDAO", "ServiceStatDAO", "RepairOrderDAO", "BillDAO"],
                ["Customer", "Appointment", "Service", "ServiceStat", "RepairOrder", "UsedService", "Bill", "User"])
deploy(H / "h8-trien-khai.png", "garaman", ["PC khách hàng", "PC nhân viên quản lí"], "garaman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=29, system="GaraMan", title="Hệ thống quản lý gara ô tô GaraMan",
    f1="Đặt lịch hẹn trực tuyến", f2="Thống kê dịch vụ/phụ tùng theo doanh thu",
    intro="Hai chức năng: (1) khách hàng **đặt lịch hẹn trực tuyến**; (2) NV quản lí **thống kê dịch vụ/phụ tùng theo "
          "doanh thu**. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể. "
          "Phần 3 trình bày cho dịch vụ; phụ tùng làm tương tự.",
    uc_para="Tác nhân: Khách hàng, NV quản lí. «include»: các bước bắt buộc; «extend»: xem các lần dùng và xem hóa "
            "đơn chỉ xảy ra khi NV click vào một dòng.",
    scen1=dict(name="Đặt lịch hẹn trực tuyến", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web GaraMan."),
        ("Hậu điều kiện", "Lịch hẹn được lưu."),
        ("Kịch bản chính", [
            "1. Khách An chọn menu **Đặt lịch hẹn**.",
            "2. Giao diện chọn ngày giờ hiện ra: ô ngày, danh sách giờ, nút **Tiếp tục**.",
            "3. An chọn ngày 15/12/2026.",
            "4. Hệ thống hiện các giờ còn trống: 8:00, 9:00, 13:00, 15:00.",
            "5. An chọn 9:00, bấm **Tiếp tục**.",
            "6. Giao diện nhập thông tin hiện ra: họ tên, điện thoại, email, nút **Xác nhận**.",
            "7. An nhập Nguyễn Văn An, 0912 345 678, an@gmail.com, bấm **Xác nhận**.",
            "8. Hệ thống lưu lịch hẹn, báo \"Đặt lịch thành công 9:00 ngày 15/12/2026\".",
        ]),
        ("Ngoại lệ", ["4.1. Ngày đã kín lịch: hệ thống báo, An chọn ngày khác.",
                      "7.1. Số điện thoại đã có (khách cũ): hệ thống dùng lại khách đó, không thêm mới."]),
    ]),
    scen2=dict(name="Thống kê dịch vụ/phụ tùng theo doanh thu", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hà đã đăng nhập."),
        ("Hậu điều kiện", "Hà xem được thống kê, các lần dùng và hóa đơn tương ứng."),
        ("Kịch bản chính", [
            "1. Hà chọn menu **Xem báo cáo**, rồi chọn **Thống kê dịch vụ theo doanh thu**.",
            "2. Giao diện thống kê hiện ra: ô ngày bắt đầu, ngày kết thúc, nút **Thống kê**, bảng kết quả.",
            "3. Hà nhập 01/10/2026 – 30/11/2026, bấm **Thống kê**.",
            "4. Hệ thống hiện bảng xếp giảm dần theo doanh thu: 1 | Bảo dưỡng định kỳ | 38 lần | 22.800.000 đ; "
            "2 | Thay má phanh | 41 lần | 8.200.000 đ; 3 | Thay dầu | 52 lần | 7.800.000 đ.",
            "5. Hà click Thay má phanh.",
            "6. Hệ thống hiện các lần dùng: 05/10 | 29A-123.45 | Lê Văn Cường | 200.000 đ; 07/10 | 30F-678.90 | "
            "Phạm Quốc Huy | 200.000 đ; …",
            "7. Hà click lần 05/10 – 29A-123.45.",
            "8. Hệ thống hiện hóa đơn tương ứng: khách Lê Văn Cường, ngày 05/10/2026; DV Thay má phanh 200.000 đ; "
            "PT Má phanh trước 450.000 đ; …; tổng 3.100.000 đ.",
        ]),
        ("Ngoại lệ", ["4.1. Không có hóa đơn trong khoảng thời gian: hệ thống báo, Hà chọn lại.",
                      "1.1. Hà chọn **Thống kê phụ tùng theo doanh thu**: các bước giống trên, với phụ tùng."]),
    ]),
    ent_bullets=[
        "Khách hàng → **Customer**; lịch hẹn → **Appointment**; lần sửa xe → **RepairOrder**; hóa đơn → **Bill**; "
        "NV → **User**.",
        "Dịch vụ, phụ tùng dùng trong một lần sửa kèm giá, số lượng → **UsedService**, **UsedSparePart**; danh "
        "mục → **Service**, **SparePart**.",
        "Số lần dùng, doanh thu là số liệu tính từ hóa đơn → ở pha thiết kế dùng lớp **ServiceStat** (và "
        "**SparePartStat**) kế thừa Service (SparePart), không lưu bảng riêng.",
        "Ngày giờ hẹn, ngày bắt đầu, kết thúc → thuộc tính/tham số. Báo cáo, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h2": 10, "h3": 7, "h4": 12, "h5": 7, "h6": 15},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
