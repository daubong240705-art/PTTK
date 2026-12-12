"""Đề 21 – RestMan: khách hàng tìm thông tin món ăn; NV kho nhập nguyên liệu từ nhà cung cấp.

Tìm món ăn giống hệt Đề 22 nên dùng lại hình 3, 5 của Đề 22 (chạy de22.py trước).
"""
import shutil
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
DE22 = ROOT.parent / "Bai lam thu - De 22" / "hinh"
for f in ("h3-giao-tiep-1.png", "h5-thiet-ke-1.png"):
    shutil.copy(DE22 / f, H / f)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "RestMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV kho", 640)],
    mains=[("tim", "Tìm kiếm\nthông tin món ăn", "kh", 200), ("nhap", "Nhập nguyên liệu", "nv", 700)],
    subs=[("ct", "Xem chi tiết món ăn", "tim", 200), ("dn", "Đăng nhập", "nhap", 470),
          ("ncc", "Tìm nhà cung cấp\ntheo tên", "nhap", 640), ("nl", "Tìm nguyên liệu\ntheo tên", "nhap", 810),
          ("hd", "In hóa đơn,\nthanh toán", "nhap", 980)],
    extends=[("tncc", "Thêm nhà\ncung cấp mới", "ncc"), ("tnl", "Thêm nguyên\nliệu mới", "nl")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("user", 0, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("ib", 0, 1, "ImportBill", ["-importDate", "-totalAmount", "-note"]),
     ("sup", 0, 2, "Supplier", ["-name", "-address", "-phone", "-email"]),
     ("dish", 1, 0, "Dish", ["-name", "-type", "-price", "-description"]),
     ("ii", 1, 1, "ImportedIngredient", ["-quantity", "-price"]),
     ("ing", 1, 2, "Ingredient", ["-name", "-unit", "-price", "-quantity"])],
    [("user", "ib", "1", "*"), ("sup", "ib", "1", "*"), ("ib", "ii", "1", "*"), ("ing", "ii", "1", "*")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Nhập nguyên liệu", "NV kho",
     forms=[("home", ":WarehouseHomeFrm", 120), ("ss", ":SearchSupplierFrm", 500), ("im", ":ImportFrm", 940),
            ("bill", ":ImportBillFrm", 1320)],
     daos=[("sd", ":SupplierDAO", 500), ("id", ":IngredientDAO", 940), ("bd", ":ImportBillDAO", 1320)],
     amsgs={"home": [("1: chọn menu Nhập nguyên liệu", True)],
            "ss": [("3: nhập tên NCC, click Tìm", True), ("5: [chưa có] nhập thông tin NCC,\nclick Thêm mới", True),
                   ("7: chọn NCC", True)],
            "im": [("9*: nhập tên nguyên liệu, click Tìm", True),
                   ("11*: [chưa có] nhập nguyên liệu mới,\nclick Thêm", True),
                   ("13*: chọn nguyên liệu, nhập SL", True), ("14: click Xác nhận", True)],
            "bill": [("16: click Lưu và In", True), ("18: in hóa đơn, thanh toán", False)]},
     fmsgs=[("home", "ss", [("2: SearchSupplierFrm(u)", True)]), ("ss", "im", [("8: ImportFrm(u, s)", True)]),
            ("im", "bill", [("15: ImportBillFrm(u, b)", True)])],
     dmsgs=[("ss", "sd", [("4: searchSupplier(name)", True), ("6: [chưa có] addSupplier(s)", True)]),
            ("im", "id", [("10*: searchIngredient(name)", True), ("12*: [chưa có] addIngredient(i)", True)]),
            ("bill", "bd", [("17: addImportBill(b)", True)])],
     note="Dấu *: thông điệp lặp cho mỗi nguyên liệu nhập.")

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "WarehouseHomeFrm", ["-user: User", "-btnImport: JButton"],
                  ["+WarehouseHomeFrm(u: User)", AP]),
                 ("ss", "SearchSupplierFrm", ["-txtName: JTextField", "-tblSupplier: JTable", "-btnAddNew: JButton"],
                  ["+SearchSupplierFrm(u: User)", AP]),
                 ("im", "ImportFrm", ["-supplier: Supplier", "-txtKey: JTextField", "-tblIngredient: JTable",
                                      "-txtQuantity: JTextField", "-tblImported: JTable", "-bill: ImportBill"],
                  ["+ImportFrm(u: User, s: Supplier)", AP]),
                 ("bill", "ImportBillFrm", ["-bill: ImportBill", "-tblDetail: JTable", "-btnSave: JButton"],
                  ["+ImportBillFrm(u: User,", "    b: ImportBill)", AP])],
          daos=[("sd", "SupplierDAO", ["+searchSupplier(name: String):", "    Supplier[]",
                                       "+addSupplier(s: Supplier): boolean"], "ss"),
                ("id", "IngredientDAO", ["+searchIngredient(name: String):", "    Ingredient[]",
                                         "+addIngredient(i: Ingredient):", "    boolean"], "im"),
                ("bd", "ImportBillDAO", ["+addImportBill(b: ImportBill):", "    boolean"], "bill")],
          ents=[("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-supplier: Supplier",
                                      "-user: User", "-list: ImportedIngredient[]"]),
                ("ii", "ImportedIngredient", ["-id: int", "-ingredient: Ingredient", "-quantity: float",
                                              "-price: float"]),
                ("ing", "Ingredient", ["-id: int", "-name: String", "-unit: String", "-price: float",
                                       "-quantity: float"]),
                ("sup", "Supplier", ["-id: int", "-name: String", "-address: String", "-phone: String"])],
          ent_rels=[("ib", "ii"), ("ii", "ing"), ("ib", "sup")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "restman",
                ["CustomerHomeFrm", "SearchDishFrm", "DishDetailFrm", "WarehouseHomeFrm", "SearchSupplierFrm",
                 "ImportFrm", "ImportBillFrm"],
                ["DAO", "DishDAO", "SupplierDAO", "IngredientDAO", "ImportBillDAO"],
                ["User", "Dish", "Supplier", "Ingredient", "ImportBill", "ImportedIngredient"])
deploy(H / "h8-trien-khai.png", "restman", ["PC khách hàng", "PC nhân viên kho"], "restman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=21, system="RestMan", title="Hệ thống quản lý nhà hàng RestMan",
    f1="Tìm kiếm thông tin món ăn", f2="Nhập nguyên liệu",
    intro="Hai chức năng: (1) khách hàng **tìm kiếm thông tin món ăn**; (2) NV kho **nhập nguyên liệu** từ nhà cung "
          "cấp. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV kho. «include»: các bước con bắt buộc; «extend»: thêm nhà cung cấp / nguyên "
            "liệu mới chỉ xảy ra khi tìm không thấy.",
    scen1=dict(name="Tìm kiếm thông tin món ăn", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web RestMan."),
        ("Hậu điều kiện", "Khách xem được thông tin chi tiết món ăn."),
        ("Kịch bản chính", [
            "1. Khách Lan chọn menu **Tìm thông tin món ăn**.",
            "2. Giao diện tìm kiếm hiện ra: ô tên món, nút **Tìm**, bảng kết quả.",
            "3. Lan nhập \"gà\", bấm **Tìm**.",
            "4. Hệ thống hiện: Gà rang muối – 180.000 đ; Gà hấp lá chanh – 220.000 đ; Cơm gà xối mỡ – 65.000 đ.",
            "5. Lan click Gà hấp lá chanh.",
            "6. Hệ thống hiện chi tiết: tên, thể loại món chính, giá 220.000 đ/con, mô tả \"gà ri hấp, chấm muối "
            "tiêu chanh\".",
        ]),
        ("Ngoại lệ", ["4.1. Không có món chứa từ khóa: hệ thống báo không tìm thấy."]),
    ]),
    scen2=dict(name="Nhập nguyên liệu", rows=[
        ("Tác nhân", "NV kho"),
        ("Tiền điều kiện", "NV kho Tâm đã đăng nhập."),
        ("Hậu điều kiện", "Hóa đơn nhập được lưu và in; tồn kho nguyên liệu tăng."),
        ("Kịch bản chính", [
            "1. Tâm chọn menu **Nhập nguyên liệu**.",
            "2. Giao diện tìm NCC hiện ra: ô tên, nút **Tìm**, nút **Thêm mới**, bảng kết quả.",
            "3. Tâm nhập \"thực phẩm\", bấm **Tìm**; hệ thống hiện: 2 | Thực phẩm sạch Ba Vì | 0243 555 666; 5 | "
            "Thực phẩm Hà Nội | 0243 777 888.",
            "4. Tâm chọn Thực phẩm sạch Ba Vì.",
            "5. Giao diện nhập nguyên liệu hiện ra: ô tên, nút **Tìm**, **Thêm mới**, bảng kết quả, ô số lượng, "
            "bảng đã nhập, nút **Xác nhận**.",
            "6. Tâm nhập \"gà\", bấm **Tìm**; hệ thống hiện Gà ri (kg, 120.000 đ/kg, tồn 8 kg).",
            "7. Tâm chọn Gà ri, nhập 20 kg, bấm **Thêm**. Lặp bước 6–7 với \"chanh\": Chanh tươi 5 kg × 30.000 đ.",
            "8. Tâm bấm **Xác nhận**; hóa đơn nhập hiện ra: NCC, 2 dòng, tổng 2.550.000 đ.",
            "9. Tâm bấm **Lưu và In**; hệ thống lưu, in hóa đơn; Tâm thanh toán 2.550.000 đ cho NCC.",
        ]),
        ("Ngoại lệ", [
            "3.1. Chưa có NCC: Tâm bấm **Thêm mới**, nhập tên, địa chỉ, điện thoại; hệ thống lưu rồi sang bước 5.",
            "6.1. Chưa có nguyên liệu: Tâm bấm **Thêm mới**, nhập tên, đơn vị, đơn giá; hệ thống lưu rồi hiện trong "
            "bảng kết quả.",
        ]),
    ]),
    ent_bullets=[
        "NV kho → **User**; nhà cung cấp → **Supplier**; nguyên liệu → **Ingredient**; món ăn → **Dish**.",
        "Hóa đơn nhập → **ImportBill**; mỗi dòng nguyên liệu nhập kèm số lượng, đơn giá (quan hệ n-n giữa hóa "
        "đơn và nguyên liệu) → **ImportedIngredient**.",
        "Dish chỉ dùng cho chức năng tìm kiếm; quan hệ món ăn – nguyên liệu nằm ngoài hai chức năng này.",
        "Tên, đơn vị, số lượng, đơn giá, ngày nhập, tổng tiền → thuộc tính. Menu, kho → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV kho; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 9, "h4": 15, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
