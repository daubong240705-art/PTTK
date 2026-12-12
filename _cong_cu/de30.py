"""Đề 30 – GaraMan: khách hàng tìm thông tin dịch vụ/phụ tùng; NV quản lí thống kê khách hàng theo doanh thu.

Chức năng tìm kiếm giống hệt Đề 26 nên dùng lại hình 3, 5 của Đề 26 (chạy de26.py trước).
"""
import shutil
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
DE26 = ROOT.parent / "Bai lam thu - De 26" / "hinh"
for f in ("h3-giao-tiep-1.png", "h5-thiet-ke-1.png"):
    shutil.copy(DE26 / f, H / f)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "GaraMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV quản lí", 640)],
    mains=[("tim", "Tìm thông tin\ndịch vụ/phụ tùng", "kh", 200),
           ("tk", "Thống kê khách hàng\ntheo doanh thu", "nv", 700)],
    subs=[("ct", "Xem chi tiết\ndịch vụ/phụ tùng", "tim", 200), ("dn", "Đăng nhập", "tk", 500),
          ("tg", "Chọn khoảng thời\ngian thống kê", "tk", 680),
          ("lan", "Xem các lần\nsửa xe của khách", "tk", 880, "extend")],
    extends=[("hd", "Xem hóa đơn\nchi tiết", "lan")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 1, "Customer", ["-fullName", "-phone", "-address", "-email"]),
     ("bill", 0, 0, "Bill", ["-paymentDate", "-totalAmount", "-paymentType"]),
     ("user", 1, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("ro", 1, 1, "RepairOrder", ["-receiveDate", "-licensePlate", "-carModel", "-status"]),
     ("us", 1, 2, "UsedService", ["-price", "-quantity"]),
     ("sp", 2, 0, "SparePart", ["-name", "-unit", "-price", "-quantity"]),
     ("usp", 2, 1, "UsedSparePart", ["-price", "-quantity"]),
     ("svc", 2, 2, "Service", ["-name", "-price", "-description"])],
    [("cus", "ro", "1", "*"), ("bill", "ro", "0..1", "1", {"sides": ("right", "left"), "ta": 0.75, "tb": 0.2}), ("user", "ro", "1", "*"), ("ro", "us", "1", "*"),
     ("ro", "usp", "1", "*"), ("sp", "usp", "1", "*"), ("svc", "us", "1", "*")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Thống kê khách hàng theo doanh thu", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("sel", ":SelectStatFrm", 400), ("cs", ":CustomerStatFrm", 720),
            ("cr", ":CustomerRepairFrm", 1040), ("bd", ":BillDetailFrm", 1340)],
     daos=[("csd", ":CustomerStatDAO", 720), ("rod", ":RepairOrderDAO", 1040), ("bdd", ":BillDAO", 1340)],
     amsgs={"home": [("1: chọn menu Xem báo cáo", True)],
            "sel": [("3: chọn TK khách hàng theo doanh thu", True)],
            "cs": [("5: chọn ngày bắt đầu, kết thúc,\nclick Thống kê", True), ("7: click một khách hàng", True)],
            "cr": [("10: click một lần sửa xe", True)],
            "bd": [("13: hiện hóa đơn chi tiết", False)]},
     fmsgs=[("home", "sel", [("2: SelectStatFrm(u)", True)]), ("sel", "cs", [("4: CustomerStatFrm(u)", True)]),
            ("cs", "cr", [("8: CustomerRepairFrm(u, cs, start, end)", True)]),
            ("cr", "bd", [("11: BillDetailFrm(u, ro)", True)])],
     dmsgs=[("cs", "csd", [("6: getCustomerStat(start, end)", True)]),
            ("cr", "rod", [("9: getRepairOrderOfCustomer(\ncs, start, end)", True)]),
            ("bd", "bdd", [("12: getBillDetail(ro)", True)])])

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnReport: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("sel", "SelectStatFrm", ["-btnCustomerStat: JButton"], ["+SelectStatFrm(u: User)", AP]),
                 ("cs", "CustomerStatFrm", ["-txtStart: JTextField", "-txtEnd: JTextField", "-btnStat: JButton",
                                            "-tblStat: JTable", "-list: CustomerStat[]"],
                  ["+CustomerStatFrm(u: User)", AP]),
                 ("cr", "CustomerRepairFrm", ["-stat: CustomerStat", "-tblRepair: JTable", "-list: RepairOrder[]"],
                  ["+CustomerRepairFrm(u: User,", "    cs: CustomerStat, start: Date,", "    end: Date)", AP]),
                 ("bd", "BillDetailFrm", ["-bill: Bill", "-tblService: JTable", "-tblSparePart: JTable"],
                  ["+BillDetailFrm(u: User,", "    ro: RepairOrder)"])],
          daos=[("csd", "CustomerStatDAO", ["+getCustomerStat(start: Date,", "    end: Date): CustomerStat[]"], "cs"),
                ("rod", "RepairOrderDAO", ["+getRepairOrderOfCustomer(", "    c: Customer, start: Date,",
                                           "    end: Date): RepairOrder[]"], "cr"),
                ("bdd", "BillDAO", ["+getBillDetail(ro: RepairOrder):", "    Bill"], "bd")],
          ents=[("cst", "CustomerStat", ["-totalRepair: int", "-totalRevenue: float"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String", "-address: String"]),
                ("ro", "RepairOrder", ["-id: int", "-receiveDate: Date", "-customer: Customer",
                                       "-services: UsedService[]", "-spareParts: UsedSparePart[]"]),
                ("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float",
                                  "-repairOrder: RepairOrder"]),
                ("us", "UsedService", ["-id: int", "-service: Service", "-price: float", "-quantity: int"]),
                ("usp", "UsedSparePart", ["-id: int", "-sparePart: SparePart", "-price: float", "-quantity: int"])],
          ent_rels=[("cst", "cus", "gen"), ("ro", "cus"), ("bill", "ro"), ("ro", "us"), ("ro", "usp")],
          note="CustomerStat kế thừa Customer, chứa số liệu thống kê (không lưu bảng riêng). Thoi rỗng ở lớp chứa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "garaman",
                ["CustomerHomeFrm", "SearchServiceFrm", "DetailFrm", "ManagerHomeFrm", "SelectStatFrm",
                 "CustomerStatFrm", "CustomerRepairFrm", "BillDetailFrm"],
                ["DAO", "ServiceDAO", "SparePartDAO", "CustomerStatDAO", "RepairOrderDAO", "BillDAO"],
                ["Service", "SparePart", "Customer", "CustomerStat", "RepairOrder", "UsedService", "UsedSparePart",
                 "Bill", "User"])
deploy(H / "h8-trien-khai.png", "garaman", ["PC khách hàng", "PC nhân viên quản lí"], "garaman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=30, system="GaraMan", title="Hệ thống quản lý gara ô tô GaraMan",
    f1="Tìm thông tin dịch vụ/phụ tùng", f2="Thống kê khách hàng theo doanh thu",
    intro="Hai chức năng: (1) khách hàng **tìm thông tin dịch vụ/phụ tùng**; (2) NV quản lí **thống kê khách hàng "
          "theo doanh thu**. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp "
          "thực thể.",
    uc_para="Tác nhân: Khách hàng, NV quản lí. «include»: các bước con bắt buộc; «extend»: xem các lần sửa xe và "
            "xem hóa đơn chỉ xảy ra khi NV click vào một dòng.",
    scen1=dict(name="Tìm thông tin dịch vụ/phụ tùng", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web GaraMan."),
        ("Hậu điều kiện", "Khách hàng xem được thông tin chi tiết dịch vụ/phụ tùng."),
        ("Kịch bản chính", [
            "1. Khách An chọn menu **Tìm dịch vụ/phụ tùng**.",
            "2. Giao diện tìm kiếm hiện ra: ô từ khóa, nút **Tìm**.",
            "3. An nhập \"phanh\", bấm **Tìm**.",
            "4. Hệ thống hiện danh sách: DV Thay má phanh 200.000 đ; DV Bảo dưỡng phanh 350.000 đ; "
            "PT Má phanh trước Vios 450.000 đ; PT Dầu phanh DOT4 120.000 đ.",
            "5. An click \"Má phanh trước Vios\".",
            "6. Hệ thống hiện chi tiết: tên, đơn vị (bộ), đơn giá 450.000 đ, còn 12 bộ, mô tả \"dùng cho Toyota "
            "Vios 2014–2022\".",
        ]),
        ("Ngoại lệ", ["4.1. Không có DV/PT nào chứa \"phanh\": hệ thống báo không tìm thấy, An nhập từ khóa khác."]),
    ]),
    scen2=dict(name="Thống kê khách hàng theo doanh thu", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hà đã đăng nhập."),
        ("Hậu điều kiện", "Hà xem được thống kê và hóa đơn chi tiết."),
        ("Kịch bản chính", [
            "1. Hà chọn menu **Xem báo cáo**.",
            "2. Giao diện chọn loại thống kê hiện ra; Hà chọn **Thống kê khách hàng theo doanh thu**.",
            "3. Giao diện thống kê hiện ra: ô ngày bắt đầu, ngày kết thúc, nút **Thống kê**, bảng kết quả.",
            "4. Hà nhập 01/10/2026 – 30/11/2026, bấm **Thống kê**.",
            "5. Hệ thống hiện bảng xếp giảm dần theo doanh thu: 1 | Lê Văn Cường | 4 lần | 12.500.000 đ; "
            "2 | Phạm Quốc Huy | 2 lần | 8.200.000 đ; 3 | Nguyễn Văn An | 1 lần | 1.450.000 đ.",
            "6. Hà click dòng Lê Văn Cường.",
            "7. Hệ thống hiện 4 lần sửa xe: 05/10 (3.100.000 đ), 20/10 (650.000 đ), 02/11 (7.900.000 đ), "
            "25/11 (850.000 đ).",
            "8. Hà click lần 02/11.",
            "9. Hệ thống hiện hóa đơn: biển số 29A-123.45; DV Thay má phanh 200.000 đ; PT Má phanh trước "
            "450.000 đ; …; tổng 7.900.000 đ.",
        ]),
        ("Ngoại lệ", ["5.1. Ngày kết thúc trước ngày bắt đầu hoặc không có hóa đơn: hệ thống báo, Hà chọn lại."]),
    ]),
    ent_bullets=[
        "Khách hàng → **Customer**; lần sửa xe → **RepairOrder**; hóa đơn → **Bill** (mỗi lần sửa có tối đa một "
        "hóa đơn); NV → **User**.",
        "Dịch vụ, phụ tùng dùng trong một lần sửa kèm giá, số lượng → **UsedService**, **UsedSparePart**; danh "
        "mục → **Service**, **SparePart**.",
        "Doanh thu, số lần sửa là số liệu tính từ hóa đơn → ở pha thiết kế dùng lớp **CustomerStat** kế thừa "
        "Customer, không lưu bảng riêng.",
        "Ngày bắt đầu, ngày kết thúc, tổng tiền → thuộc tính/tham số. Báo cáo, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 9, "h4": 12.5, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
