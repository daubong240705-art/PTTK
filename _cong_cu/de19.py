"""Đề 19 – RestMan: NV quản lí sửa thông tin món ăn; khách hàng đặt món trực tuyến."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "RestMan",
    actors=[("ql", "NV quản lí", 150), ("kh", "Khách hàng", 690)],
    mains=[("sua", "Sửa thông tin\nmón ăn", "ql", 200), ("dat", "Đặt món trực tuyến", "kh", 740)],
    subs=[("dn", "Đăng nhập", "sua", 110), ("tim", "Tìm món ăn theo\ntên/thể loại", ("sua", "dat"), 470),
          ("ban", "Tìm bàn đã đặt\ntheo tên/SĐT", "dat", 740), ("sl", "Chọn món,\nnhập số lượng", "dat", 920)],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email"]),
     ("bk", 0, 1, "Booking", ["-bookingTime", "-numberOfPeople", "-status", "-note"]),
     ("tbl", 0, 2, "Table", ["-name", "-capacity", "-description"]),
     ("user", 1, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("od", 1, 1, "OrderedDish", ["-quantity", "-price"]),
     ("dish", 1, 2, "Dish", ["-name", "-type", "-price", "-description"])],
    [("cus", "bk", "1", "*"), ("tbl", "bk", "1", "*"), ("bk", "od", "1", "*"), ("dish", "od", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Sửa thông tin món ăn", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("md", ":ManageDishFrm", 420), ("sd", ":SearchDishFrm", 760),
            ("ed", ":EditDishFrm", 1100)],
     daos=[("dd", ":DishDAO", 930)],
     amsgs={"home": [("1: chọn menu Quản lí món ăn", True)],
            "md": [("3: chọn Sửa thông tin món ăn", True)],
            "sd": [("5: nhập tên món, click Tìm", True), ("7: chọn một món", True)],
            "ed": [("9: sửa thông tin, click Sửa", True), ("11: thông báo thành công", False)]},
     fmsgs=[("home", "md", [("2: ManageDishFrm(u)", True)]), ("md", "sd", [("4: SearchDishFrm(u)", True)]),
            ("sd", "ed", [("8: EditDishFrm(u, d)", True)])],
     dmsgs=[("sd", "dd", [("6: searchDish(key)", True)]), ("ed", "dd", [("10: updateDish(d)", True)])])

comm(H / "h4-giao-tiep-2.png", "Đặt món trực tuyến", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 120), ("sb", ":SearchBookingFrm", 480), ("od", ":OrderDishFrm", 900)],
     daos=[("bd", ":BookingDAO", 480), ("dd", ":DishDAO", 780), ("odd", ":OrderedDishDAO", 1040)],
     amsgs={"home": [("1: chọn menu Đặt món", True)],
            "sb": [("3: nhập tên/SĐT, click Tìm", True), ("5: chọn bàn đã đặt của mình", True)],
            "od": [("7*: nhập tên/thể loại món, click Tìm", True), ("9*: chọn món, nhập số lượng", True),
                   ("10: click Xác nhận", True), ("12: thông báo thành công", False)]},
     fmsgs=[("home", "sb", [("2: SearchBookingFrm()", True)]), ("sb", "od", [("6: OrderDishFrm(b)", True)])],
     dmsgs=[("sb", "bd", [("4: searchBooking(key)", True)]), ("od", "dd", [("8*: searchDish(key, type)", True)]),
            ("od", "odd", [("11: addOrderedDish(b)", True)])],
     note="Dấu *: lặp cho mỗi món khách muốn đặt.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnManageDish: JButton"],
                  ["+ManagerHomeFrm(u: User)", AP]),
                 ("md", "ManageDishFrm", ["-btnAdd: JButton", "-btnEdit: JButton", "-btnDelete: JButton"],
                  ["+ManageDishFrm(u: User)", AP]),
                 ("sd", "SearchDishFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblDish: JTable"],
                  ["+SearchDishFrm(u: User)", AP]),
                 ("ed", "EditDishFrm", ["-dish: Dish", "-txtName: JTextField", "-cbxType: JComboBox",
                                        "-txtPrice: JTextField", "-txtDescription: JTextArea", "-btnSave: JButton"],
                  ["+EditDishFrm(u: User, d: Dish)", AP])],
          daos=[("dd", "DishDAO", ["+searchDish(key: String): Dish[]", "+updateDish(d: Dish): boolean"], "sd")],
          extra_dao_links=[("ed", "dd")],
          ents=[("dish", "Dish", ["-id: int", "-name: String", "-type: String", "-price: float",
                                  "-description: String"]),
                ("user", "User", ["-id: int", "-username: String", "-fullName: String", "-position: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "CustomerHomeFrm", ["-btnOrder: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("sb", "SearchBookingFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblBooking: JTable"],
                  ["+SearchBookingFrm()", AP]),
                 ("od", "OrderDishFrm", ["-booking: Booking", "-txtKey: JTextField", "-cbxType: JComboBox",
                                         "-tblDish: JTable", "-txtQuantity: JTextField", "-tblOrdered: JTable",
                                         "-btnConfirm: JButton"], ["+OrderDishFrm(b: Booking)", AP])],
          daos=[("bd", "BookingDAO", ["+searchBooking(key: String):", "    Booking[]"], "sb"),
                ("dd", "DishDAO", ["+searchDish(key: String,", "    type: String): Dish[]"], "od"),
                ("odd", "OrderedDishDAO", ["+addOrderedDish(b: Booking):", "    boolean"], "od")],
          ents=[("bk", "Booking", ["-id: int", "-bookingTime: Date", "-numberOfPeople: int", "-customer: Customer",
                                   "-table: Table", "-dishes: OrderedDish[]"]),
                ("odish", "OrderedDish", ["-id: int", "-dish: Dish", "-quantity: int", "-price: float"]),
                ("dish", "Dish", ["-id: int", "-name: String", "-type: String", "-price: float"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String"]),
                ("tbl", "Table", ["-id: int", "-name: String", "-capacity: int"])],
          ent_rels=[("bk", "odish"), ("odish", "dish"), ("bk", "cus"), ("bk", "tbl")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "restman",
                ["ManagerHomeFrm", "ManageDishFrm", "SearchDishFrm", "EditDishFrm", "CustomerHomeFrm",
                 "SearchBookingFrm", "OrderDishFrm"],
                ["DAO", "DishDAO", "BookingDAO", "OrderedDishDAO"],
                ["User", "Customer", "Table", "Booking", "Dish", "OrderedDish"])
deploy(H / "h8-trien-khai.png", "restman", ["PC khách hàng", "PC nhân viên quản lí"], "restman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=19, system="RestMan", title="Hệ thống quản lý nhà hàng RestMan",
    f1="Sửa thông tin món ăn", f2="Đặt món trực tuyến",
    intro="Hai chức năng: (1) NV quản lí **sửa thông tin món ăn**; (2) khách hàng **đặt món trực tuyến** cho bàn đã "
          "đặt. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: NV quản lí, Khách hàng. Ca sử dụng Tìm món ăn được cả hai chức năng «include» (dùng lại).",
    scen1=dict(name="Sửa thông tin món ăn", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Tuấn đã đăng nhập."),
        ("Hậu điều kiện", "Thông tin món ăn được cập nhật."),
        ("Kịch bản chính", [
            "1. Tuấn chọn menu **Quản lí món ăn**.",
            "2. Giao diện quản lí món hiện ra: nút **Thêm**, **Sửa**, **Xóa**; Tuấn chọn **Sửa**.",
            "3. Giao diện tìm món hiện ra: ô tên món, nút **Tìm**, bảng kết quả.",
            "4. Tuấn nhập \"lẩu\", bấm **Tìm**.",
            "5. Hệ thống hiện: 12 | Lẩu thái hải sản | Lẩu | 350.000 đ; 15 | Lẩu nấm | Lẩu | 250.000 đ.",
            "6. Tuấn chọn Lẩu thái hải sản.",
            "7. Giao diện sửa món hiện thông tin hiện tại: tên, thể loại, giá, mô tả, nút **Sửa**.",
            "8. Tuấn đổi giá thành 380.000 đ, bấm **Sửa**.",
            "9. Hệ thống lưu và báo sửa thành công.",
        ]),
        ("Ngoại lệ", ["5.1. Không có món chứa \"lẩu\": bảng trống, Tuấn nhập tên khác.",
                      "8.1. Giá để trống hoặc âm: hệ thống báo nhập lại."]),
    ]),
    scen2=dict(name="Đặt món trực tuyến", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách đã đặt bàn trước; vào trang web RestMan."),
        ("Hậu điều kiện", "Danh sách món được lưu vào bàn đã đặt."),
        ("Kịch bản chính", [
            "1. Khách Mai chọn menu **Đặt món**.",
            "2. Giao diện tìm bàn đặt hiện ra: ô tên/SĐT, nút **Tìm**.",
            "3. Mai nhập 0912 222 333, bấm **Tìm**.",
            "4. Hệ thống hiện: bàn B05, 19:00 ngày 20/12/2026, 4 người.",
            "5. Mai chọn bàn B05.",
            "6. Giao diện đặt món hiện ra: ô tên món, hộp thể loại, nút **Tìm**, bảng kết quả, ô số lượng, "
            "bảng món đã chọn, nút **Xác nhận**.",
            "7. Mai chọn thể loại \"Lẩu\", bấm **Tìm**; hệ thống hiện Lẩu thái hải sản 380.000 đ, Lẩu nấm 250.000 đ.",
            "8. Mai chọn Lẩu thái hải sản, số lượng 1. Lặp bước 7–8: chọn Rau muống xào tỏi × 2, Nước cam × 4.",
            "9. Mai bấm **Xác nhận**; hệ thống lưu và báo đặt món thành công.",
        ]),
        ("Ngoại lệ", ["4.1. Không tìm thấy bàn đã đặt: hệ thống báo, Mai kiểm tra lại tên/SĐT.",
                      "9.1. Chưa chọn món nào: hệ thống báo và giữ nguyên giao diện."]),
    ]),
    ent_bullets=[
        "Món ăn → **Dish**; bàn → **Table**; khách hàng → **Customer**; NV quản lí → **User**.",
        "Bàn đã đặt (một lần đặt bàn của khách) → **Booking**.",
        "Một booking có nhiều món, mỗi món kèm số lượng, giá lúc đặt (quan hệ n-n) → **OrderedDish**.",
        "Tên món, thể loại, giá, số lượng, giờ đặt → thuộc tính. Menu, giao diện → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 17, "h4": 15, "h5": 19, "h6": 19},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
