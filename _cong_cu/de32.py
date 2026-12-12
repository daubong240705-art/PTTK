"""Đề 32 – ShopMan: khách hàng đăng kí thành viên; NV quản lí nhập hàng từ nhà cung cấp, thanh toán cho NCC."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "ShopMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV quản lí", 640)],
    mains=[("dk", "Đăng kí\nthành viên", "kh", 200), ("nhap", "Nhập hàng từ\nnhà cung cấp", "nv", 700)],
    subs=[("dn", "Đăng nhập", "nhap", 470), ("ncc", "Tìm nhà cung cấp\ntheo tên", "nhap", 640),
          ("mh", "Tìm mặt hàng,\nnhập SL + đơn giá", "nhap", 810), ("hd", "In hóa đơn nhập,\nthanh toán cho NCC", "nhap", 980)],
    extends=[("tncc", "Thêm nhà\ncung cấp mới", "ncc"), ("tmh", "Thêm mặt\nhàng mới", "mh")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email", "-address", "-memberCode"]),
     ("ib", 0, 1, "ImportBill", ["-importDate", "-totalAmount", "-note"]),
     ("sup", 0, 2, "Supplier", ["-name", "-address", "-phone", "-email"]),
     ("user", 1, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("ii", 1, 1, "ImportedItem", ["-quantity", "-price"]),
     ("item", 1, 2, "Item", ["-name", "-unit", "-price", "-quantity", "-description"])],
    [("user", "ib", "1", "*"), ("sup", "ib", "1", "*"), ("ib", "ii", "1", "*"), ("item", "ii", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Đăng kí thành viên", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("reg", ":RegisterMemberFrm", 560)],
     daos=[("cd", ":CustomerDAO", 560)],
     amsgs={"home": [("1: chọn menu Đăng kí thành viên", True)],
            "reg": [("3: nhập thông tin khách hàng,\nclick Thêm", True), ("5: thông báo thành công", False)]},
     fmsgs=[("home", "reg", [("2: RegisterMemberFrm()", True)])],
     dmsgs=[("reg", "cd", [("4: addCustomer(c)", True)])])

comm(H / "h4-giao-tiep-2.png", "Nhập hàng từ nhà cung cấp", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("ss", ":SearchSupplierFrm", 500), ("im", ":ImportFrm", 940),
            ("bill", ":ImportBillFrm", 1320)],
     daos=[("sd", ":SupplierDAO", 500), ("id", ":ItemDAO", 940), ("bd", ":ImportBillDAO", 1320)],
     amsgs={"home": [("1: chọn menu Nhập hàng", True)],
            "ss": [("3: nhập tên NCC, click Tìm", True), ("5: [chưa có] nhập thông tin NCC,\nclick Thêm mới", True),
                   ("7: chọn NCC", True)],
            "im": [("9*: nhập tên mặt hàng, click Tìm", True), ("11*: [chưa có] nhập mặt hàng mới,\nclick Thêm", True),
                   ("13*: chọn mặt hàng, nhập SL, đơn giá", True), ("14: click Submit", True)],
            "bill": [("16: click Thanh toán và In", True), ("18: báo thành công, in hóa đơn", False)]},
     fmsgs=[("home", "ss", [("2: SearchSupplierFrm(u)", True)]), ("ss", "im", [("8: ImportFrm(u, s)", True)]),
            ("im", "bill", [("15: ImportBillFrm(u, b)", True)])],
     dmsgs=[("ss", "sd", [("4: searchSupplier(name)", True), ("6: [chưa có] addSupplier(s)", True)]),
            ("im", "id", [("10*: searchItem(name)", True), ("12*: [chưa có] addItem(i)", True)]),
            ("bill", "bd", [("17: addImportBill(b)", True)])],
     note="Dấu *: thông điệp lặp cho mỗi mặt hàng nhập.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "CustomerHomeFrm", ["-btnRegister: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("reg", "RegisterMemberFrm", ["-txtFullName: JTextField", "-txtPhone: JTextField",
                                               "-txtEmail: JTextField", "-txtAddress: JTextField",
                                               "-btnAdd: JButton"], ["+RegisterMemberFrm()", AP])],
          daos=[("cd", "CustomerDAO", ["+addCustomer(c: Customer): boolean"], "reg")],
          ents=[("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String", "-email: String",
                                     "-address: String", "-memberCode: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnImport: JButton"],
                  ["+ManagerHomeFrm(u: User)", AP]),
                 ("ss", "SearchSupplierFrm", ["-txtName: JTextField", "-tblSupplier: JTable", "-btnAddNew: JButton"],
                  ["+SearchSupplierFrm(u: User)", AP]),
                 ("im", "ImportFrm", ["-supplier: Supplier", "-txtKey: JTextField", "-tblItem: JTable",
                                      "-txtQuantity: JTextField", "-txtPrice: JTextField", "-tblImported: JTable",
                                      "-bill: ImportBill"], ["+ImportFrm(u: User, s: Supplier)", AP]),
                 ("bill", "ImportBillFrm", ["-bill: ImportBill", "-tblDetail: JTable", "-btnPay: JButton"],
                  ["+ImportBillFrm(u: User,", "    b: ImportBill)", AP])],
          daos=[("sd", "SupplierDAO", ["+searchSupplier(name: String):", "    Supplier[]",
                                       "+addSupplier(s: Supplier): boolean"], "ss"),
                ("id", "ItemDAO", ["+searchItem(name: String): Item[]", "+addItem(i: Item): boolean"], "im"),
                ("bd", "ImportBillDAO", ["+addImportBill(b: ImportBill):", "    boolean"], "bill")],
          ents=[("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-supplier: Supplier",
                                      "-user: User", "-list: ImportedItem[]"]),
                ("ii", "ImportedItem", ["-id: int", "-item: Item", "-quantity: int", "-price: float"]),
                ("item", "Item", ["-id: int", "-name: String", "-unit: String", "-price: float", "-quantity: int"]),
                ("sup", "Supplier", ["-id: int", "-name: String", "-address: String", "-phone: String"])],
          ent_rels=[("ib", "ii"), ("ii", "item"), ("ib", "sup")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "shopman",
                ["CustomerHomeFrm", "RegisterMemberFrm", "ManagerHomeFrm", "SearchSupplierFrm", "ImportFrm",
                 "ImportBillFrm"],
                ["DAO", "CustomerDAO", "SupplierDAO", "ItemDAO", "ImportBillDAO"],
                ["User", "Customer", "Supplier", "Item", "ImportBill", "ImportedItem"])
deploy(H / "h8-trien-khai.png", "shopman", ["PC khách hàng", "PC nhân viên quản lí"], "shopman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=32, system="ShopMan", title="Hệ thống bán hàng bách hóa trực tuyến ShopMan",
    f1="Đăng kí thành viên", f2="Nhập hàng từ nhà cung cấp",
    intro="Hai chức năng: (1) khách hàng **đăng kí thành viên**; (2) NV quản lí **nhập hàng từ nhà cung cấp**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV quản lí. «include»: các bước con bắt buộc; «extend»: thêm nhà cung cấp / mặt hàng "
            "mới chỉ xảy ra khi tìm không thấy.",
    scen1=dict(name="Đăng kí thành viên", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web ShopMan, chưa là thành viên."),
        ("Hậu điều kiện", "Thông tin khách được lưu, khách có mã thành viên."),
        ("Kịch bản chính", [
            "1. Khách Hoa chọn menu **Đăng kí thành viên**.",
            "2. Giao diện đăng kí hiện ra: ô họ tên, số điện thoại, email, địa chỉ, nút **Thêm**.",
            "3. Hoa nhập: Nguyễn Thị Hoa, 0936 222 333, hoa.nt@gmail.com, Cầu Giấy – Hà Nội; bấm **Thêm**.",
            "4. Hệ thống lưu thông tin, cấp mã thành viên KH03021 và báo đăng kí thành công.",
        ]),
        ("Ngoại lệ", ["4.1. Số điện thoại đã đăng kí: hệ thống báo trùng, Hoa nhập lại."]),
    ]),
    scen2=dict(name="Nhập hàng từ nhà cung cấp", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Nam đã đăng nhập."),
        ("Hậu điều kiện", "Hóa đơn nhập được lưu, in và thanh toán; tồn kho mặt hàng tăng."),
        ("Kịch bản chính", [
            "1. Nam chọn menu **Nhập hàng**.",
            "2. Giao diện tìm NCC hiện ra: ô tên, nút **Tìm**, nút **Thêm mới**, bảng kết quả.",
            "3. Nam nhập \"Vinamilk\", bấm **Tìm**; hệ thống hiện: 3 | Vinamilk – CN Hà Nội | 024 3826 1234; 11 | "
            "Nhà phân phối Vinamilk Long Biên | 024 3872 5566.",
            "4. Nam chọn Vinamilk – CN Hà Nội.",
            "5. Giao diện nhập hàng hiện ra: ô tên mặt hàng, nút **Tìm**, **Thêm mới**, bảng kết quả, ô số lượng, "
            "ô đơn giá, bảng đã nhập, nút **Submit**.",
            "6. Nam nhập \"sữa tươi\", bấm **Tìm**; hệ thống hiện Sữa tươi Vinamilk 1 L (tồn 40 hộp).",
            "7. Nam chọn sữa tươi, nhập SL 200, đơn giá 26.000 đ, bấm **Thêm**. Lặp bước 6–7 với \"sữa chua\": "
            "Sữa chua Vinamilk lốc 4 hộp, SL 150, đơn giá 22.000 đ.",
            "8. Nam bấm **Submit**; hóa đơn nhập hiện ra: NCC, 2 dòng, tổng 8.500.000 đ.",
            "9. Nam bấm **Thanh toán và In**; hệ thống lưu, báo nhập thành công và in hóa đơn nhập để thanh toán cho NCC.",
        ]),
        ("Ngoại lệ", [
            "3.1. Chưa có NCC: Nam bấm **Thêm mới**, nhập tên, địa chỉ, điện thoại; hệ thống lưu rồi sang bước 5.",
            "6.1. Chưa có mặt hàng: Nam bấm **Thêm mới**, nhập tên, đơn vị, giá bán, mô tả; hệ thống lưu rồi hiện "
            "trong bảng kết quả.",
        ]),
    ]),
    ent_bullets=[
        "Khách hàng thành viên → **Customer**; NV quản lí → **User**; nhà cung cấp → **Supplier**; mặt hàng bách hóa "
        "→ **Item**.",
        "Hóa đơn nhập → **ImportBill**; mỗi dòng mặt hàng nhập kèm số lượng, đơn giá (quan hệ n-n giữa hóa đơn và "
        "mặt hàng) → **ImportedItem**.",
        "Customer chỉ dùng cho chức năng đăng kí; quan hệ của nó với đơn hàng nằm ngoài hai chức năng này.",
        "Họ tên, điện thoại, đơn vị, số lượng, đơn giá, ngày nhập, tổng tiền → thuộc tính. Menu, kho → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 8, "h4": 15, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
