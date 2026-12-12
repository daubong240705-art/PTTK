"""Đề 7 – QLST (siêu thị điện máy): khách hàng đăng kí thành viên; NV kho nhập hàng từ nhà cung cấp."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "QLST",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV kho", 640)],
    mains=[("dk", "Đăng kí\nthành viên", "kh", 200), ("nhap", "Nhập hàng từ\nnhà cung cấp", "nv", 700)],
    subs=[("dn", "Đăng nhập", "nhap", 470), ("ncc", "Tìm nhà cung cấp\ntheo tên", "nhap", 640),
          ("mh", "Tìm mặt hàng,\nnhập SL + đơn giá", "nhap", 810), ("hd", "In hóa đơn nhập", "nhap", 980)],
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
     ("item", 1, 2, "Item", ["-name", "-brand", "-price", "-quantity", "-warranty"])],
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

comm(H / "h4-giao-tiep-2.png", "Nhập hàng từ nhà cung cấp", "NV kho",
     forms=[("home", ":WarehouseHomeFrm", 120), ("ss", ":SearchSupplierFrm", 500), ("im", ":ImportFrm", 940),
            ("bill", ":ImportBillFrm", 1320)],
     daos=[("sd", ":SupplierDAO", 500), ("id", ":ItemDAO", 940), ("bd", ":ImportBillDAO", 1320)],
     amsgs={"home": [("1: chọn menu Nhập hàng", True)],
            "ss": [("3: nhập tên NCC, click Tìm", True), ("5: [chưa có] nhập thông tin NCC,\nclick Thêm mới", True),
                   ("7: chọn NCC", True)],
            "im": [("9*: nhập tên mặt hàng, click Tìm", True), ("11*: [chưa có] nhập mặt hàng mới,\nclick Thêm", True),
                   ("13*: chọn mặt hàng, nhập SL, đơn giá", True), ("14: click Submit", True)],
            "bill": [("16: click Lưu và In", True), ("18: báo thành công, in hóa đơn nhập", False)]},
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
          forms=[("home", "WarehouseHomeFrm", ["-user: User", "-btnImport: JButton"],
                  ["+WarehouseHomeFrm(u: User)", AP]),
                 ("ss", "SearchSupplierFrm", ["-txtName: JTextField", "-tblSupplier: JTable", "-btnAddNew: JButton"],
                  ["+SearchSupplierFrm(u: User)", AP]),
                 ("im", "ImportFrm", ["-supplier: Supplier", "-txtKey: JTextField", "-tblItem: JTable",
                                      "-txtQuantity: JTextField", "-txtPrice: JTextField", "-tblImported: JTable",
                                      "-bill: ImportBill"], ["+ImportFrm(u: User, s: Supplier)", AP]),
                 ("bill", "ImportBillFrm", ["-bill: ImportBill", "-tblDetail: JTable", "-btnSave: JButton"],
                  ["+ImportBillFrm(u: User,", "    b: ImportBill)", AP])],
          daos=[("sd", "SupplierDAO", ["+searchSupplier(name: String):", "    Supplier[]",
                                       "+addSupplier(s: Supplier): boolean"], "ss"),
                ("id", "ItemDAO", ["+searchItem(name: String): Item[]", "+addItem(i: Item): boolean"], "im"),
                ("bd", "ImportBillDAO", ["+addImportBill(b: ImportBill):", "    boolean"], "bill")],
          ents=[("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-supplier: Supplier",
                                      "-user: User", "-list: ImportedItem[]"]),
                ("ii", "ImportedItem", ["-id: int", "-item: Item", "-quantity: int", "-price: float"]),
                ("item", "Item", ["-id: int", "-name: String", "-brand: String", "-price: float", "-quantity: int"]),
                ("sup", "Supplier", ["-id: int", "-name: String", "-address: String", "-phone: String"])],
          ent_rels=[("ib", "ii"), ("ii", "item"), ("ib", "sup")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "qlst",
                ["CustomerHomeFrm", "RegisterMemberFrm", "WarehouseHomeFrm", "SearchSupplierFrm", "ImportFrm",
                 "ImportBillFrm"],
                ["DAO", "CustomerDAO", "SupplierDAO", "ItemDAO", "ImportBillDAO"],
                ["User", "Customer", "Supplier", "Item", "ImportBill", "ImportedItem"])
deploy(H / "h8-trien-khai.png", "qlst", ["PC khách hàng", "PC nhân viên kho"], "qlst_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=7, system="QLST", title="Hệ thống quản lý siêu thị điện máy QLST",
    f1="Đăng kí thành viên", f2="Nhập hàng từ nhà cung cấp",
    intro="Hai chức năng: (1) khách hàng **đăng kí thành viên**; (2) NV kho **nhập hàng từ nhà cung cấp**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV kho. «include»: các bước con bắt buộc; «extend»: thêm nhà cung cấp / mặt hàng "
            "mới chỉ xảy ra khi tìm không thấy.",
    scen1=dict(name="Đăng kí thành viên", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web QLST, chưa là thành viên."),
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
        ("Tác nhân", "NV kho"),
        ("Tiền điều kiện", "NV kho Nam đã đăng nhập."),
        ("Hậu điều kiện", "Hóa đơn nhập được lưu và in; tồn kho mặt hàng tăng."),
        ("Kịch bản chính", [
            "1. Nam chọn menu **Nhập hàng**.",
            "2. Giao diện tìm NCC hiện ra: ô tên, nút **Tìm**, nút **Thêm mới**, bảng kết quả.",
            "3. Nam nhập \"Samsung\", bấm **Tìm**; hệ thống hiện: 4 | Samsung Vina | 028 3915 7310; 9 | Phân phối "
            "Samsung miền Bắc | 024 3555 1234.",
            "4. Nam chọn Phân phối Samsung miền Bắc.",
            "5. Giao diện nhập hàng hiện ra: ô tên mặt hàng, nút **Tìm**, **Thêm mới**, bảng kết quả, ô số lượng, "
            "ô đơn giá, bảng đã nhập, nút **Submit**.",
            "6. Nam nhập \"tủ lạnh\", bấm **Tìm**; hệ thống hiện Tủ lạnh Samsung 236 L (tồn 3).",
            "7. Nam chọn tủ lạnh, nhập SL 10, đơn giá 5.200.000 đ, bấm **Thêm**. Lặp bước 6–7 với \"máy giặt\": "
            "Máy giặt Samsung 9 kg, SL 5, đơn giá 6.100.000 đ.",
            "8. Nam bấm **Submit**; hóa đơn nhập hiện ra: NCC, 2 dòng, tổng 82.500.000 đ.",
            "9. Nam bấm **Lưu và In**; hệ thống lưu, báo nhập thành công và in hóa đơn nhập.",
        ]),
        ("Ngoại lệ", [
            "3.1. Chưa có NCC: Nam bấm **Thêm mới**, nhập tên, địa chỉ, điện thoại; hệ thống lưu rồi sang bước 5.",
            "6.1. Chưa có mặt hàng: Nam bấm **Thêm mới**, nhập tên, hãng, giá bán, bảo hành; hệ thống lưu rồi hiện "
            "trong bảng kết quả.",
        ]),
    ]),
    ent_bullets=[
        "Khách hàng thành viên → **Customer**; NV kho → **User**; nhà cung cấp → **Supplier**; mặt hàng điện máy "
        "→ **Item**.",
        "Hóa đơn nhập → **ImportBill**; mỗi dòng mặt hàng nhập kèm số lượng, đơn giá (quan hệ n-n giữa hóa đơn và "
        "mặt hàng) → **ImportedItem**.",
        "Customer chỉ dùng cho chức năng đăng kí; quan hệ của nó với đơn hàng nằm ngoài hai chức năng này.",
        "Họ tên, điện thoại, hãng, số lượng, đơn giá, ngày nhập, tổng tiền → thuộc tính. Menu, kho → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV kho; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 8, "h4": 15, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
