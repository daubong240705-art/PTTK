"""Đề 28 – GaraMan: khách hàng tìm thông tin dịch vụ/phụ tùng; NV bán hàng nhận thanh toán.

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
    actors=[("kh", "Khách hàng", 150), ("nv", "NV bán hàng", 660)],
    mains=[("tim", "Tìm thông tin\ndịch vụ/phụ tùng", "kh", 200), ("tt", "Nhận thanh toán", "nv", 720)],
    subs=[("ct", "Xem chi tiết\ndịch vụ/phụ tùng", "tim", 200), ("dn", "Đăng nhập", "tt", 470),
          ("tkh", "Tìm khách hàng\ntheo tên", "tt", 640), ("xem", "Xem hóa đơn\nchi tiết", "tt", 810),
          ("in", "In hóa đơn,\nnhận tiền", "tt", 980)],
    extends=[("bs", "Bổ sung dịch vụ/\nphụ tùng", "xem")],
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
    [("cus", "ro", "1", "*"), ("bill", "ro", "0..1", "1", {"sides": ("right", "left"), "ta": 0.75, "tb": 0.2}),
     ("user", "bill", "1", "*"), ("ro", "us", "1", "*"),
     ("ro", "usp", "1", "*"), ("sp", "usp", "1", "*"), ("svc", "us", "1", "*")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Nhận thanh toán", "NV bán hàng",
     forms=[("home", ":SaleHomeFrm", 140), ("sc", ":SearchCustomerFrm", 520), ("bf", ":BillFrm", 900)],
     daos=[("cd", ":CustomerDAO", 520), ("rod", ":RepairOrderDAO", 760), ("bd", ":BillDAO", 1040)],
     amsgs={"home": [("1: chọn menu Thanh toán", True)],
            "sc": [("3: nhập tên khách, click Tìm", True), ("5: chọn khách", True)],
            "bf": [("8: click Xác nhận", True), ("10: in hóa đơn, nhận tiền", False)]},
     fmsgs=[("home", "sc", [("2: SearchCustomerFrm(u)", True)]), ("sc", "bf", [("6: BillFrm(u, c)", True)])],
     dmsgs=[("sc", "cd", [("4: searchCustomer(key)", True)]),
            ("bf", "rod", [("7: getUnpaidRepairOrder(c)", True)]),
            ("bf", "bd", [("9: addBill(b)", True)])])

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "SaleHomeFrm", ["-user: User", "-btnPayment: JButton"], ["+SaleHomeFrm(u: User)", AP]),
                 ("sc", "SearchCustomerFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblCustomer: JTable"],
                  ["+SearchCustomerFrm(u: User)", AP]),
                 ("bf", "BillFrm", ["-bill: Bill", "-tblService: JTable", "-tblSparePart: JTable",
                                    "-lblTotal: JLabel", "-btnConfirm: JButton"],
                  ["+BillFrm(u: User, c: Customer)", AP])],
          daos=[("cd", "CustomerDAO", ["+searchCustomer(key: String):", "    Customer[]"], "sc"),
                ("rod", "RepairOrderDAO", ["+getUnpaidRepairOrder(", "    c: Customer): RepairOrder"], "bf"),
                ("bd", "BillDAO", ["+addBill(b: Bill): boolean"], "bf")],
          ents=[("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String"]),
                ("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float",
                                  "-repairOrder: RepairOrder", "-user: User"]),
                ("ro", "RepairOrder", ["-id: int", "-receiveDate: Date", "-licensePlate: String",
                                       "-customer: Customer", "-services: UsedService[]",
                                       "-spareParts: UsedSparePart[]"]),
                ("us", "UsedService", ["-id: int", "-service: Service", "-price: float", "-quantity: int"]),
                ("usp", "UsedSparePart", ["-id: int", "-sparePart: SparePart", "-price: float", "-quantity: int"])],
          ent_rels=[("bill", "ro"), ("ro", "us"), ("ro", "usp"), ("ro", "cus")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "garaman",
                ["CustomerHomeFrm", "SearchServiceFrm", "DetailFrm", "SaleHomeFrm", "SearchCustomerFrm", "BillFrm"],
                ["DAO", "ServiceDAO", "SparePartDAO", "CustomerDAO", "RepairOrderDAO", "BillDAO"],
                ["Service", "SparePart", "Customer", "RepairOrder", "UsedService", "UsedSparePart", "Bill", "User"])
deploy(H / "h8-trien-khai.png", "garaman", ["PC khách hàng", "PC nhân viên bán hàng"], "garaman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=28, system="GaraMan", title="Hệ thống quản lý gara ô tô GaraMan",
    f1="Tìm thông tin dịch vụ/phụ tùng", f2="Nhận thanh toán",
    intro="Hai chức năng: (1) khách hàng **tìm thông tin dịch vụ/phụ tùng**; (2) NV bán hàng **nhận thanh toán** "
          "từ khách. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV bán hàng (khách chỉ trả tiền tại quầy, không thao tác trên hệ thống ở ca "
            "này). «include»: các bước con bắt buộc; «extend»: bổ sung dịch vụ/phụ tùng chỉ xảy ra khi hóa đơn còn "
            "thiếu.",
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
    scen2=dict(name="Nhận thanh toán", rows=[
        ("Tác nhân", "NV bán hàng"),
        ("Tiền điều kiện", "NV bán hàng Bình đã đăng nhập; xe của khách Cường đã sửa xong."),
        ("Hậu điều kiện", "Hóa đơn được lưu và in; phiếu sửa chuyển trạng thái đã thanh toán."),
        ("Kịch bản chính", [
            "1. Bình chọn menu **Thanh toán**.",
            "2. Giao diện tìm khách hiện ra: ô tên khách, nút **Tìm**, bảng kết quả.",
            "3. Bình nhập \"Cường\", bấm **Tìm**; hệ thống hiện: Lê Văn Cường – 0987 654 321; Phạm Quốc Cường – "
            "0901 112 223.",
            "4. Bình chọn Lê Văn Cường.",
            "5. Hệ thống hiện hóa đơn của phiếu sửa xe 29A-123.45 nhận ngày 15/12/2026: DV Thay dầu 1 × 150.000 đ; "
            "DV Thay má phanh 1 × 200.000 đ; PT Dầu Castrol 4 L 1 × 650.000 đ; PT Má phanh trước 1 × 450.000 đ; "
            "tổng 1.450.000 đ.",
            "6. Bình bấm **Xác nhận**; hệ thống lưu hóa đơn và in.",
            "7. Bình đưa hóa đơn cho Cường và nhận 1.450.000 đ.",
        ]),
        ("Ngoại lệ", ["3.1. Không tìm thấy khách: Bình hỏi lại tên hoặc số điện thoại.",
                      "5.1. Hóa đơn thiếu lọc gió khách đã thay: Bình bấm **Bổ sung**, tìm \"lọc gió\", chọn PT "
                      "Lọc gió Vios 1 × 180.000 đ; tổng thành 1.630.000 đ, quay lại bước 6."]),
    ]),
    ent_bullets=[
        "Khách hàng → **Customer**; lần sửa xe (phiếu sửa) → **RepairOrder**; hóa đơn → **Bill** (mỗi phiếu sửa có "
        "tối đa một hóa đơn); NV bán hàng → **User**.",
        "Dịch vụ, phụ tùng đã dùng trong một lần sửa kèm giá, số lượng → **UsedService**, **UsedSparePart**; danh "
        "mục → **Service**, **SparePart**.",
        "Tên khách, đơn giá, thành tiền, tổng tiền, ngày thanh toán → thuộc tính. Menu, quầy → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV bán hàng; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 12, "h4": 13},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
