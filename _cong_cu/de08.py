"""Đề 8 – ShopMan: NV quản lí sửa thông tin mặt hàng; khách hàng đặt hàng trực tuyến (giỏ hàng)."""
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
    actors=[("ql", "NV quản lí", 150), ("kh", "Khách hàng", 690)],
    mains=[("sua", "Sửa thông tin\nmặt hàng", "ql", 200), ("dat", "Đặt hàng trực tuyến", "kh", 740)],
    subs=[("dn", "Đăng nhập", "sua", 110), ("tim", "Tìm mặt hàng\ntheo tên", ("sua", "dat"), 470),
          ("gio", "Thêm vào giỏ hàng", "dat", 740), ("xn", "Xác nhận giỏ hàng", "dat", 920)],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-address", "-email"]),
     ("order", 0, 1, "Order", ["-orderDate", "-shippingAddress", "-status", "-totalAmount"]),
     ("user", 1, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("oi", 1, 1, "OrderedItem", ["-quantity", "-price"]),
     ("item", 1, 2, "Item", ["-name", "-unit", "-price", "-quantity", "-description"])],
    [("cus", "order", "1", "*"), ("order", "oi", "1", "*"), ("item", "oi", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Sửa thông tin mặt hàng", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("mi", ":ManageItemFrm", 420), ("s", ":SearchItemFrm", 760),
            ("e", ":EditItemFrm", 1100)],
     daos=[("id", ":ItemDAO", 930)],
     amsgs={"home": [("1: chọn menu Quản lí mặt hàng", True)],
            "mi": [("3: chọn Sửa thông tin mặt hàng", True)],
            "s": [("5: nhập tên mặt hàng, click Tìm", True), ("7: chọn một mặt hàng", True)],
            "e": [("9: sửa thông tin, click Sửa", True), ("11: thông báo thành công", False)]},
     fmsgs=[("home", "mi", [("2: ManageItemFrm(u)", True)]), ("mi", "s", [("4: SearchItemFrm(u)", True)]),
            ("s", "e", [("8: EditItemFrm(u, i)", True)])],
     dmsgs=[("s", "id", [("6: searchItem(key)", True)]), ("e", "id", [("10: updateItem(i)", True)])])

comm(H / "h4-giao-tiep-2.png", "Đặt hàng trực tuyến", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("of", ":OrderFrm", 520), ("cart", ":CartFrm", 900)],
     daos=[("id", ":ItemDAO", 520), ("od", ":OrderDAO", 900)],
     amsgs={"home": [("1: chọn menu Đặt hàng", True)],
            "of": [("3*: nhập tên mặt hàng, click Tìm", True), ("5*: chọn mặt hàng, nhập số lượng,\n"
                                                                "click Thêm vào giỏ", True),
                   ("6: click Xem giỏ hàng", True)],
            "cart": [("8: click Đặt hàng", True), ("10: thông báo thành công", False)]},
     fmsgs=[("home", "of", [("2: OrderFrm(c)", True)]), ("of", "cart", [("7: CartFrm(c, o)", True)])],
     dmsgs=[("of", "id", [("4*: searchItem(key)", True)]), ("cart", "od", [("9: addOrder(o)", True)])],
     note="Dấu *: lặp cho mỗi mặt hàng khách muốn đặt.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnManageItem: JButton"],
                  ["+ManagerHomeFrm(u: User)", AP]),
                 ("mi", "ManageItemFrm", ["-btnAdd: JButton", "-btnEdit: JButton", "-btnDelete: JButton"],
                  ["+ManageItemFrm(u: User)", AP]),
                 ("s", "SearchItemFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblItem: JTable"],
                  ["+SearchItemFrm(u: User)", AP]),
                 ("e", "EditItemFrm", ["-item: Item", "-txtName: JTextField", "-txtUnit: JTextField",
                                       "-txtPrice: JTextField", "-txtDescription: JTextArea", "-btnSave: JButton"],
                  ["+EditItemFrm(u: User, i: Item)", AP])],
          daos=[("id", "ItemDAO", ["+searchItem(key: String): Item[]", "+updateItem(i: Item): boolean"], "s")],
          extra_dao_links=[("e", "id")],
          ents=[("item", "Item", ["-id: int", "-name: String", "-unit: String", "-price: float", "-quantity: int",
                                  "-description: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "CustomerHomeFrm", ["-customer: Customer", "-btnOrder: JButton"],
                  ["+CustomerHomeFrm(c: Customer)", AP]),
                 ("of", "OrderFrm", ["-order: Order", "-txtKey: JTextField", "-btnSearch: JButton",
                                     "-tblItem: JTable", "-txtQuantity: JTextField", "-btnAddToCart: JButton",
                                     "-btnViewCart: JButton"], ["+OrderFrm(c: Customer)", AP]),
                 ("cart", "CartFrm", ["-order: Order", "-tblCart: JTable", "-lblTotal: JLabel",
                                      "-txtAddress: JTextField", "-btnOrder: JButton"],
                  ["+CartFrm(c: Customer, o: Order)", AP])],
          daos=[("id", "ItemDAO", ["+searchItem(key: String): Item[]"], "of"),
                ("od", "OrderDAO", ["+addOrder(o: Order): boolean"], "cart")],
          ents=[("order", "Order", ["-id: int", "-orderDate: Date", "-shippingAddress: String", "-status: String",
                                    "-totalAmount: float", "-customer: Customer", "-items: OrderedItem[]"]),
                ("oi", "OrderedItem", ["-id: int", "-item: Item", "-quantity: int", "-price: float"]),
                ("item", "Item", ["-id: int", "-name: String", "-price: float", "-quantity: int"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String", "-address: String"])],
          ent_rels=[("order", "oi"), ("oi", "item"), ("order", "cus")],
          note="Giỏ hàng là đối tượng Order đang tạo trong bộ nhớ, chỉ lưu khi khách bấm Đặt hàng. Thoi rỗng ở lớp chứa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "shopman",
                ["ManagerHomeFrm", "ManageItemFrm", "SearchItemFrm", "EditItemFrm", "CustomerHomeFrm", "OrderFrm",
                 "CartFrm"],
                ["DAO", "ItemDAO", "OrderDAO"],
                ["User", "Customer", "Item", "Order", "OrderedItem"])
deploy(H / "h8-trien-khai.png", "shopman", ["PC nhân viên quản lí", "PC khách hàng"], "shopman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=8, system="ShopMan", title="Hệ thống bán hàng bách hóa trực tuyến ShopMan",
    f1="Sửa thông tin mặt hàng", f2="Đặt hàng trực tuyến",
    intro="Hai chức năng: (1) NV quản lí **sửa thông tin mặt hàng**; (2) khách hàng **đặt hàng trực tuyến** qua giỏ "
          "hàng. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: NV quản lí, Khách hàng. Ca \"Tìm mặt hàng theo tên\" dùng chung cho cả hai ca sử dụng chính. "
            "«include»: các bước con bắt buộc.",
    scen1=dict(name="Sửa thông tin mặt hàng", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hà đã đăng nhập."),
        ("Hậu điều kiện", "Thông tin mặt hàng được cập nhật."),
        ("Kịch bản chính", [
            "1. Hà chọn menu **Quản lí mặt hàng**, rồi chọn **Sửa thông tin mặt hàng**.",
            "2. Giao diện tìm kiếm hiện ra; Hà nhập \"sữa tươi\", bấm **Tìm**.",
            "3. Hệ thống hiện: Sữa tươi Vinamilk 1 L – 32.000 đ; Sữa tươi TH True Milk 1 L – 35.000 đ.",
            "4. Hà chọn Sữa tươi TH True Milk 1 L.",
            "5. Giao diện sửa hiện thông tin hiện tại; Hà đổi giá thành 34.000 đ, mô tả \"khuyến mãi tháng 12\"; "
            "bấm **Sửa**.",
            "6. Hệ thống lưu và báo sửa thành công.",
        ]),
        ("Ngoại lệ", ["5.1. Giá nhập không hợp lệ (âm, chữ): hệ thống báo, Hà nhập lại."]),
    ]),
    scen2=dict(name="Đặt hàng trực tuyến", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách Hoa đã đăng nhập trang web ShopMan."),
        ("Hậu điều kiện", "Đơn hàng được lưu với trạng thái chờ duyệt."),
        ("Kịch bản chính", [
            "1. Hoa chọn menu **Đặt hàng**.",
            "2. Giao diện đặt hàng hiện ra: ô tên mặt hàng, nút **Tìm**, bảng kết quả, ô số lượng, nút **Thêm vào "
            "giỏ**, nút **Xem giỏ hàng**.",
            "3. Hoa nhập \"sữa tươi\", bấm **Tìm**; chọn Sữa tươi TH 1 L, nhập 5, bấm **Thêm vào giỏ**.",
            "4. Hoa nhập \"bánh mì\", bấm **Tìm**; chọn Bánh mì sandwich, nhập 2, bấm **Thêm vào giỏ**.",
            "5. Hoa bấm **Xem giỏ hàng**; hệ thống hiện: Sữa tươi TH 1 L × 5 = 170.000 đ; Bánh mì sandwich × 2 = "
            "70.000 đ; tổng 240.000 đ; địa chỉ giao: Thanh Xuân – Hà Nội.",
            "6. Hoa bấm **Đặt hàng**; hệ thống lưu đơn và báo đặt hàng thành công.",
        ]),
        ("Ngoại lệ", ["3.1. Số lượng đặt lớn hơn số còn trong kho: hệ thống báo, Hoa nhập lại.",
                      "6.1. Giỏ hàng trống: hệ thống báo, không cho đặt."]),
    ]),
    ent_bullets=[
        "Mặt hàng → **Item**; khách hàng → **Customer**; NV quản lí → **User**.",
        "Đơn hàng trực tuyến → **Order** (có trạng thái); một đơn có nhiều mặt hàng kèm số lượng, giá → "
        "**OrderedItem**.",
        "Giỏ hàng chính là đơn đang tạo, chưa lưu → không cần lớp riêng. Menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của NV quản lí và khách hàng; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h2": 11, "h3": 17, "h4": 13, "h5": 9, "h6": 17},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
