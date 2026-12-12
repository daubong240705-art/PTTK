"""Đề 22 – RestMan: khách hàng tìm kiếm thông tin món ăn; NV quản lí lên menu combo."""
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
    actors=[("kh", "Khách hàng", 150), ("nv", "NV quản lí", 640)],
    mains=[("tim", "Tìm kiếm\nthông tin món ăn", "kh", 200), ("cb", "Lên menu combo", "nv", 700)],
    subs=[("ct", "Xem chi tiết món ăn", "tim", 200), ("dn", "Đăng nhập", "cb", 470),
          ("tm", "Tìm món theo\ntên/thể loại", "cb", 640), ("chon", "Chọn món\ncho vào combo", "cb", 810),
          ("xn", "Xác nhận lưu combo", "cb", 980)],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("dish", 0, 0, "Dish", ["-name", "-type", "-price", "-description"]),
     ("cd", 0, 1, "ComboDish", ["-quantity"]),
     ("combo", 0, 2, "Combo", ["-name", "-price", "-description", "-createdDate"]),
     ("user", 1, 2, "User", ["-username", "-password", "-fullName", "-position"])],
    [("dish", "cd", "1", "*"), ("combo", "cd", "1", "*"), ("user", "combo", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Tìm kiếm thông tin món ăn", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("s", ":SearchDishFrm", 520), ("d", ":DishDetailFrm", 900)],
     daos=[("dd", ":DishDAO", 520)],
     amsgs={"home": [("1: chọn menu Tìm thông tin món ăn", True)],
            "s": [("3: nhập tên món, click Tìm", True), ("5: click một món ăn", True)],
            "d": [("7: hiện thông tin chi tiết", False)]},
     fmsgs=[("home", "s", [("2: SearchDishFrm()", True)]), ("s", "d", [("6: DishDetailFrm(d)", True)])],
     dmsgs=[("s", "dd", [("4: searchDish(key)", True)])])

comm(H / "h4-giao-tiep-2.png", "Lên menu combo", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 140), ("mc", ":ManageComboFrm", 480), ("ac", ":AddComboFrm", 860)],
     daos=[("dd", ":DishDAO", 740), ("cbd", ":ComboDAO", 980)],
     amsgs={"home": [("1: chọn menu Quản lí combo", True)],
            "mc": [("3: chọn Thêm combo mới", True)],
            "ac": [("5: nhập tên, giá combo", True), ("6*: nhập tên/thể loại món, click Tìm", True),
                   ("8*: chọn món, nhập số lượng, click Thêm", True), ("9: click Xác nhận", True),
                   ("11: thông báo thành công", False)]},
     fmsgs=[("home", "mc", [("2: ManageComboFrm(u)", True)]), ("mc", "ac", [("4: AddComboFrm(u)", True)])],
     dmsgs=[("ac", "dd", [("7*: searchDish(key, type)", True)]), ("ac", "cbd", [("10: addCombo(c)", True)])],
     note="Dấu *: lặp cho mỗi món cho vào combo.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "CustomerHomeFrm", ["-btnSearch: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("s", "SearchDishFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblDish: JTable"],
                  ["+SearchDishFrm()", AP]),
                 ("d", "DishDetailFrm", ["-dish: Dish", "-lblName: JLabel", "-lblPrice: JLabel",
                                         "-lblDescription: JLabel"], ["+DishDetailFrm(d: Dish)"])],
          daos=[("dd", "DishDAO", ["+searchDish(key: String): Dish[]"], "s")],
          ents=[("dish", "Dish", ["-id: int", "-name: String", "-type: String", "-price: float",
                                  "-description: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnCombo: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("mc", "ManageComboFrm", ["-btnAdd: JButton", "-btnEdit: JButton", "-btnDelete: JButton"],
                  ["+ManageComboFrm(u: User)", AP]),
                 ("ac", "AddComboFrm", ["-combo: Combo", "-txtName: JTextField", "-txtPrice: JTextField",
                                        "-txtKey: JTextField", "-cbxType: JComboBox", "-btnSearch: JButton",
                                        "-tblDish: JTable", "-txtQuantity: JTextField", "-btnAdd: JButton",
                                        "-tblCombo: JTable", "-btnConfirm: JButton"],
                  ["+AddComboFrm(u: User)", AP])],
          daos=[("dd", "DishDAO", ["+searchDish(key: String,", "    type: String): Dish[]"], "ac"),
                ("cbd", "ComboDAO", ["+addCombo(c: Combo): boolean"], "ac")],
          ents=[("combo", "Combo", ["-id: int", "-name: String", "-price: float", "-description: String",
                                    "-createdDate: Date", "-user: User", "-dishes: ComboDish[]"]),
                ("cd", "ComboDish", ["-id: int", "-dish: Dish", "-quantity: int"]),
                ("dish", "Dish", ["-id: int", "-name: String", "-type: String", "-price: float"]),
                ("user", "User", ["-id: int", "-fullName: String", "-position: String"])],
          ent_rels=[("combo", "cd"), ("cd", "dish"), ("combo", "user")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "restman",
                ["CustomerHomeFrm", "SearchDishFrm", "DishDetailFrm", "ManagerHomeFrm", "ManageComboFrm",
                 "AddComboFrm"],
                ["DAO", "DishDAO", "ComboDAO"],
                ["User", "Dish", "Combo", "ComboDish"])
deploy(H / "h8-trien-khai.png", "restman", ["PC khách hàng", "PC nhân viên quản lí"], "restman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=22, system="RestMan", title="Hệ thống quản lý nhà hàng RestMan",
    f1="Tìm kiếm thông tin món ăn", f2="Lên menu combo",
    intro="Hai chức năng: (1) khách hàng **tìm kiếm thông tin món ăn**; (2) NV quản lí **lên menu combo**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV quản lí. «include»: các bước con bắt buộc của ca sử dụng chính.",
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
    scen2=dict(name="Lên menu combo", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hùng đã đăng nhập."),
        ("Hậu điều kiện", "Combo mới cùng danh sách món được lưu."),
        ("Kịch bản chính", [
            "1. Hùng chọn menu **Quản lí combo**, rồi chọn **Thêm combo mới**.",
            "2. Giao diện thêm combo hiện ra: ô tên, giá combo; ô tên món, hộp thể loại, nút **Tìm**; bảng kết quả; "
            "ô số lượng, nút **Thêm**; bảng món trong combo; nút **Xác nhận**.",
            "3. Hùng nhập tên \"Combo gia đình 4 người\", giá 650.000 đ.",
            "4. Hùng nhập \"gà\", thể loại món chính, bấm **Tìm**; hệ thống hiện 3 món; Hùng chọn Gà rang muối, "
            "số lượng 1, bấm **Thêm**.",
            "5. Hùng tìm \"canh\" (món canh), chọn Canh chua cá lóc × 1; tìm \"nước\" (đồ uống), chọn Trà đá × 4.",
            "6. Bảng combo hiện 3 món; Hùng bấm **Xác nhận**.",
            "7. Hệ thống lưu combo và báo thành công.",
        ]),
        ("Ngoại lệ", ["4.1. Không tìm thấy món: hệ thống báo, Hùng nhập từ khóa khác.",
                      "6.1. Combo chưa có món nào: hệ thống báo, không cho xác nhận."]),
    ]),
    ent_bullets=[
        "Món ăn → **Dish**; combo → **Combo**; NV quản lí tạo combo → **User**.",
        "Một combo gồm nhiều món, một món thuộc nhiều combo (n-n), kèm số lượng → lớp liên kết **ComboDish**.",
        "Tên, giá, thể loại, số lượng → thuộc tính. Menu, thực đơn trên web → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h2": 11, "h3": 12, "h4": 14},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
