"""Đề 26 – GaraMan: khách hàng tìm thông tin dịch vụ/phụ tùng; NV kho nhập phụ tùng từ nhà cung cấp."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "GaraMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV kho", 640)],
    mains=[("tim", "Tìm thông tin\ndịch vụ/phụ tùng", "kh", 200), ("nhap", "Nhập phụ tùng", "nv", 700)],
    subs=[("ct", "Xem chi tiết\ndịch vụ/phụ tùng", "tim", 200), ("dn", "Đăng nhập", "nhap", 470),
          ("ncc", "Tìm nhà cung cấp\ntheo tên", "nhap", 640), ("pt", "Tìm phụ tùng\ntheo tên", "nhap", 810),
          ("hd", "In hóa đơn nhập", "nhap", 980)],
    extends=[("tncc", "Thêm nhà\ncung cấp mới", "ncc"), ("tpt", "Thêm phụ\ntùng mới", "pt")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("user", 0, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("ib", 0, 1, "ImportBill", ["-importDate", "-totalAmount", "-note"]),
     ("sup", 0, 2, "Supplier", ["-name", "-address", "-phone", "-email"]),
     ("svc", 1, 0, "Service", ["-name", "-price", "-description"]),
     ("isp", 1, 1, "ImportedSparePart", ["-quantity", "-price"]),
     ("sp", 1, 2, "SparePart", ["-name", "-unit", "-price", "-quantity", "-description"])],
    [("user", "ib", "1", "*"), ("sup", "ib", "1", "*"), ("ib", "isp", "1", "*"), ("sp", "isp", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Tìm thông tin dịch vụ/phụ tùng", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("s", ":SearchServiceFrm", 520), ("d", ":DetailFrm", 900)],
     daos=[("sv", ":ServiceDAO", 400), ("sp", ":SparePartDAO", 640)],
     amsgs={"home": [("1: chọn menu Tìm DV/PT", True)],
            "s": [("3: nhập từ khóa, click Tìm", True), ("6: click một DV/PT", True)],
            "d": [("8: hiện thông tin chi tiết", False)]},
     fmsgs=[("home", "s", [("2: SearchServiceFrm()", True)]), ("s", "d", [("7: DetailFrm(item)", True)])],
     dmsgs=[("s", "sv", [("4: searchService(key)", True)]), ("s", "sp", [("5: searchSparePart(key)", True)])])

comm(H / "h4-giao-tiep-2.png", "Nhập phụ tùng", "NV kho",
     forms=[("home", ":WarehouseHomeFrm", 120), ("ss", ":SearchSupplierFrm", 500), ("im", ":ImportFrm", 940),
            ("bill", ":ImportBillFrm", 1320)],
     daos=[("sd", ":SupplierDAO", 500), ("pd", ":SparePartDAO", 940), ("bd", ":ImportBillDAO", 1320)],
     amsgs={"home": [("1: chọn menu Nhập phụ tùng", True)],
            "ss": [("3: nhập tên NCC, click Tìm", True), ("5: [chưa có] nhập thông tin NCC,\nclick Thêm mới", True),
                   ("7: chọn NCC", True)],
            "im": [("9*: nhập tên phụ tùng, click Tìm", True), ("11*: [chưa có] nhập phụ tùng mới,\nclick Thêm", True),
                   ("13*: chọn phụ tùng, nhập SL, đơn giá", True), ("14: click Xác nhận", True)],
            "bill": [("16: click Lưu và In", True), ("18: thông báo, in hóa đơn nhập", False)]},
     fmsgs=[("home", "ss", [("2: SearchSupplierFrm(u)", True)]), ("ss", "im", [("8: ImportFrm(u, s)", True)]),
            ("im", "bill", [("15: ImportBillFrm(u, b)", True)])],
     dmsgs=[("ss", "sd", [("4: searchSupplier(name)", True), ("6: [chưa có] addSupplier(s)", True)]),
            ("im", "pd", [("10*: searchSparePart(name)", True), ("12*: [chưa có] addSparePart(p)", True)]),
            ("bill", "bd", [("17: addImportBill(b)", True)])],
     note="Dấu *: thông điệp lặp cho mỗi phụ tùng nhập.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "CustomerHomeFrm", ["-btnSearch: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("s", "SearchServiceFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblService: JTable",
                                            "-tblSparePart: JTable"], ["+SearchServiceFrm()", AP]),
                 ("d", "DetailFrm", ["-lblName: JLabel", "-lblPrice: JLabel", "-lblDescription: JLabel"],
                  ["+DetailFrm(s: Service)", "+DetailFrm(p: SparePart)"])],
          daos=[("sv", "ServiceDAO", ["+searchService(key: String):", "    Service[]"], "s"),
                ("sp", "SparePartDAO", ["+searchSparePart(key: String):", "    SparePart[]"], "s")],
          ents=[("svc", "Service", ["-id: int", "-name: String", "-price: float", "-description: String"]),
                ("spe", "SparePart", ["-id: int", "-name: String", "-unit: String", "-price: float",
                                      "-quantity: int", "-description: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "WarehouseHomeFrm", ["-user: User", "-btnImport: JButton"], ["+WarehouseHomeFrm(u: User)", AP]),
                 ("ss", "SearchSupplierFrm", ["-txtName: JTextField", "-tblSupplier: JTable", "-btnAddNew: JButton"],
                  ["+SearchSupplierFrm(u: User)", AP]),
                 ("im", "ImportFrm", ["-supplier: Supplier", "-txtKey: JTextField", "-tblSparePart: JTable",
                                      "-txtQuantity: JTextField", "-txtPrice: JTextField", "-tblImported: JTable",
                                      "-bill: ImportBill"], ["+ImportFrm(u: User, s: Supplier)", AP]),
                 ("bill", "ImportBillFrm", ["-bill: ImportBill", "-tblDetail: JTable", "-btnSave: JButton"],
                  ["+ImportBillFrm(u: User,", "    b: ImportBill)", AP])],
          daos=[("sd", "SupplierDAO", ["+searchSupplier(name: String):", "    Supplier[]",
                                       "+addSupplier(s: Supplier): boolean"], "ss"),
                ("pd", "SparePartDAO", ["+searchSparePart(name: String):", "    SparePart[]",
                                        "+addSparePart(p: SparePart): boolean"], "im"),
                ("bd", "ImportBillDAO", ["+addImportBill(b: ImportBill):", "    boolean"], "bill")],
          ents=[("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-supplier: Supplier",
                                      "-user: User", "-list: ImportedSparePart[]"]),
                ("isp", "ImportedSparePart", ["-id: int", "-sparePart: SparePart", "-quantity: int", "-price: float"]),
                ("sp", "SparePart", ["-id: int", "-name: String", "-unit: String", "-price: float", "-quantity: int"]),
                ("sup", "Supplier", ["-id: int", "-name: String", "-address: String", "-phone: String"]),
                ("user", "User", ["-id: int", "-username: String", "-fullName: String", "-position: String"])],
          ent_rels=[("ib", "isp"), ("isp", "sp"), ("ib", "sup"), ("ib", "user")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "garaman",
                ["CustomerHomeFrm", "SearchServiceFrm", "DetailFrm", "WarehouseHomeFrm", "SearchSupplierFrm",
                 "ImportFrm", "ImportBillFrm"],
                ["DAO", "ServiceDAO", "SparePartDAO", "SupplierDAO", "ImportBillDAO"],
                ["User", "Service", "SparePart", "Supplier", "ImportBill", "ImportedSparePart"])
deploy(H / "h8-trien-khai.png", "garaman", ["PC khách hàng", "PC nhân viên kho"], "garaman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=26, system="GaraMan", title="Hệ thống quản lý gara ô tô GaraMan",
    f1="Tìm thông tin dịch vụ/phụ tùng", f2="Nhập phụ tùng",
    intro="Hai chức năng: (1) khách hàng **tìm thông tin dịch vụ/phụ tùng**; (2) NV kho **nhập phụ tùng** từ nhà "
          "cung cấp. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV kho. «include»: các bước con bắt buộc; «extend»: thêm nhà cung cấp / phụ tùng "
            "mới chỉ xảy ra khi tìm không thấy.",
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
    scen2=dict(name="Nhập phụ tùng", rows=[
        ("Tác nhân", "NV kho"),
        ("Tiền điều kiện", "NV kho Hùng đã đăng nhập."),
        ("Hậu điều kiện", "Hóa đơn nhập được lưu, số lượng tồn của phụ tùng tăng."),
        ("Kịch bản chính", [
            "1. Hùng chọn menu **Nhập phụ tùng**.",
            "2. Giao diện tìm NCC hiện ra: ô tên, nút **Tìm**, nút **Thêm mới**, bảng kết quả.",
            "3. Hùng nhập \"Toyota\", bấm **Tìm**.",
            "4. Hệ thống hiện: 3 | Toyota Hà Đông | 0243 111 222; 8 | Phụ tùng Toyota Mỹ Đình | 0243 333 444.",
            "5. Hùng chọn NCC Toyota Hà Đông.",
            "6. Giao diện nhập phụ tùng hiện ra: ô tên phụ tùng, nút **Tìm**, nút **Thêm mới**, bảng kết quả, "
            "ô số lượng, ô đơn giá, bảng đã nhập, nút **Xác nhận**.",
            "7. Hùng nhập \"má phanh\", bấm **Tìm**; hệ thống hiện Má phanh trước Vios (tồn 12).",
            "8. Hùng chọn má phanh, nhập SL 20, đơn giá 300.000 đ, bấm **Thêm**. Lặp lại bước 7–8 với "
            "\"lọc dầu\": SL 50, đơn giá 60.000 đ.",
            "9. Hùng bấm **Xác nhận**; hóa đơn nhập hiện ra: NCC, 2 dòng phụ tùng, tổng 9.000.000 đ.",
            "10. Hùng bấm **Lưu và In**; hệ thống lưu, báo thành công và in hóa đơn nhập.",
        ]),
        ("Ngoại lệ", [
            "4.1. Chưa có NCC: Hùng bấm **Thêm mới**, nhập thông tin NCC, hệ thống lưu rồi sang bước 6.",
            "7.1. Chưa có phụ tùng: Hùng bấm **Thêm mới**, nhập tên, đơn vị, mô tả; hệ thống lưu rồi hiện trong "
            "bảng kết quả.",
        ]),
    ]),
    ent_bullets=[
        "NV kho → **User**; nhà cung cấp → **Supplier**; phụ tùng → **SparePart**; dịch vụ → **Service**.",
        "Hóa đơn nhập → **ImportBill**; mỗi dòng phụ tùng nhập kèm số lượng, đơn giá (quan hệ n-n giữa hóa đơn "
        "và phụ tùng) → **ImportedSparePart**.",
        "Service chỉ dùng cho chức năng tìm kiếm; quan hệ của nó với phiếu sửa xe nằm ngoài hai chức năng này.",
        "Tên, từ khóa, số lượng, đơn giá, ngày nhập, tổng tiền → thuộc tính. Hệ thống, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách và NV kho; tầng nghiệp vụ: máy chủ ứng dụng Java EE (Web "
                "container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 9, "h4": 15, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
