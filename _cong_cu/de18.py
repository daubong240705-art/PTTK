"""Đề 18 – RestMan: NV quản lí thêm thông tin món ăn; khách hàng đặt bàn trực tuyến."""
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
    actors=[("nv", "NV quản lí", 150), ("kh", "Khách hàng", 640)],
    mains=[("them", "Thêm thông tin\nmón ăn", "nv", 200), ("dat", "Đặt bàn trực tuyến", "kh", 700)],
    subs=[("dn", "Đăng nhập", "them", 200), ("tim", "Tìm bàn trống\ntheo ngày giờ", "dat", 560),
          ("chon", "Chọn bàn", "dat", 720), ("nhap", "Nhập thông tin\ncá nhân", "dat", 880)],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("cus", 0, 0, "Customer", ["-fullName", "-phone", "-email"]),
     ("bk", 0, 1, "Booking", ["-bookingTime", "-numberOfPeople", "-note", "-status"]),
     ("table", 0, 2, "Table", ["-name", "-capacity", "-description"]),
     ("dish", 1, 0, "Dish", ["-name", "-type", "-price", "-description"]),
     ("user", 1, 1, "User", ["-username", "-password", "-fullName", "-position"])],
    [("cus", "bk", "1", "*"), ("table", "bk", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Thêm thông tin món ăn", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 140), ("md", ":ManageDishFrm", 480), ("ad", ":AddDishFrm", 820)],
     daos=[("dd", ":DishDAO", 820)],
     amsgs={"home": [("1: chọn menu Quản lí món ăn", True)],
            "md": [("3: chọn Thêm món ăn", True)],
            "ad": [("5: nhập thông tin món, click Thêm", True), ("7: thông báo thành công", False)]},
     fmsgs=[("home", "md", [("2: ManageDishFrm(u)", True)]), ("md", "ad", [("4: AddDishFrm(u)", True)])],
     dmsgs=[("ad", "dd", [("6: addDish(d)", True)])])

comm(H / "h4-giao-tiep-2.png", "Đặt bàn trực tuyến", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("ft", ":SearchFreeTableFrm", 520), ("bi", ":BookingInfoFrm", 900)],
     daos=[("td", ":TableDAO", 520), ("bd", ":BookingDAO", 900)],
     amsgs={"home": [("1: chọn menu Đặt bàn", True)],
            "ft": [("3: chọn ngày giờ, số người, click Tìm", True), ("5: chọn một bàn", True)],
            "bi": [("7: nhập thông tin cá nhân,\nclick Xác nhận", True), ("9: thông báo thành công", False)]},
     fmsgs=[("home", "ft", [("2: SearchFreeTableFrm()", True)]), ("ft", "bi", [("6: BookingInfoFrm(t, time)", True)])],
     dmsgs=[("ft", "td", [("4: getFreeTable(time, people)", True)]), ("bi", "bd", [("8: addBooking(b)", True)])])

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnManageDish: JButton"],
                  ["+ManagerHomeFrm(u: User)", AP]),
                 ("md", "ManageDishFrm", ["-btnAdd: JButton", "-btnEdit: JButton", "-btnDelete: JButton"],
                  ["+ManageDishFrm(u: User)", AP]),
                 ("ad", "AddDishFrm", ["-txtName: JTextField", "-cbxType: JComboBox", "-txtPrice: JTextField",
                                       "-txtDescription: JTextArea", "-btnAdd: JButton"],
                  ["+AddDishFrm(u: User)", AP])],
          daos=[("dd", "DishDAO", ["+addDish(d: Dish): boolean"], "ad")],
          ents=[("dish", "Dish", ["-id: int", "-name: String", "-type: String", "-price: float",
                                  "-description: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "CustomerHomeFrm", ["-btnBooking: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("ft", "SearchFreeTableFrm", ["-txtDate: JTextField", "-cbxTime: JComboBox",
                                               "-txtPeople: JTextField", "-btnSearch: JButton", "-tblTable: JTable"],
                  ["+SearchFreeTableFrm()", AP]),
                 ("bi", "BookingInfoFrm", ["-table: Table", "-time: Date", "-txtFullName: JTextField",
                                           "-txtPhone: JTextField", "-txtEmail: JTextField", "-txtNote: JTextField",
                                           "-btnConfirm: JButton"], ["+BookingInfoFrm(t: Table, time: Date)", AP])],
          daos=[("td", "TableDAO", ["+getFreeTable(time: Date,", "    people: int): Table[]"], "ft"),
                ("bd", "BookingDAO", ["+addBooking(b: Booking): boolean"], "bi")],
          ents=[("bk", "Booking", ["-id: int", "-bookingTime: Date", "-numberOfPeople: int", "-note: String",
                                   "-status: String", "-customer: Customer", "-table: Table"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String", "-email: String"]),
                ("table", "Table", ["-id: int", "-name: String", "-capacity: int"])],
          ent_rels=[("bk", "cus"), ("bk", "table")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "restman",
                ["ManagerHomeFrm", "ManageDishFrm", "AddDishFrm", "CustomerHomeFrm", "SearchFreeTableFrm",
                 "BookingInfoFrm"],
                ["DAO", "DishDAO", "TableDAO", "BookingDAO"],
                ["User", "Dish", "Customer", "Table", "Booking"])
deploy(H / "h8-trien-khai.png", "restman", ["PC nhân viên quản lí", "PC khách hàng"], "restman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=18, system="RestMan", title="Hệ thống quản lý nhà hàng RestMan",
    f1="Thêm thông tin món ăn", f2="Đặt bàn trực tuyến",
    intro="Hai chức năng: (1) NV quản lí **thêm thông tin món ăn**; (2) khách hàng **đặt bàn trực tuyến**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: NV quản lí, Khách hàng. «include»: các bước con bắt buộc của ca sử dụng chính.",
    scen1=dict(name="Thêm thông tin món ăn", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hùng đã đăng nhập."),
        ("Hậu điều kiện", "Món ăn mới được lưu vào hệ thống."),
        ("Kịch bản chính", [
            "1. Hùng chọn menu **Quản lí món ăn**.",
            "2. Giao diện quản lí món ăn hiện ra với các nút **Thêm**, **Sửa**, **Xóa**; Hùng chọn **Thêm**.",
            "3. Giao diện thêm món hiện ra: ô tên, hộp thể loại, ô giá, ô mô tả, nút **Thêm**.",
            "4. Hùng nhập: Bò lúc lắc, món chính, 150.000 đ, \"thăn bò Úc xào khoai tây\"; bấm **Thêm**.",
            "5. Hệ thống lưu món ăn và báo thêm thành công.",
        ]),
        ("Ngoại lệ", ["5.1. Tên món đã tồn tại: hệ thống báo trùng, Hùng sửa lại tên."]),
    ]),
    scen2=dict(name="Đặt bàn trực tuyến", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web RestMan."),
        ("Hậu điều kiện", "Thông tin đặt bàn được lưu với trạng thái chờ xác nhận."),
        ("Kịch bản chính", [
            "1. Khách Bình chọn menu **Đặt bàn**.",
            "2. Giao diện tìm bàn hiện ra: ô ngày, hộp giờ, ô số người, nút **Tìm**, bảng kết quả.",
            "3. Bình chọn 24/12/2026, 19:00, 6 người; bấm **Tìm**.",
            "4. Hệ thống hiện bàn trống đủ chỗ: B05 (6 chỗ, tầng 1); B12 (8 chỗ, phòng riêng tầng 2).",
            "5. Bình chọn B12.",
            "6. Giao diện nhập thông tin hiện ra; Bình nhập: Lê Văn Bình, 0987654321, binh.le@gmail.com, ghi "
            "chú \"sinh nhật\"; bấm **Xác nhận**.",
            "7. Hệ thống lưu đặt bàn và báo đặt bàn thành công.",
        ]),
        ("Ngoại lệ", ["4.1. Không còn bàn trống: hệ thống báo, Bình chọn giờ khác."]),
    ]),
    ent_bullets=[
        "Món ăn → **Dish**; NV quản lí → **User**; khách hàng → **Customer**; bàn → **Table**.",
        "Một lần đặt bàn (khách × bàn × thời gian) → **Booking**.",
        "Ngày giờ, số người, ghi chú, trạng thái → thuộc tính của Booking. Menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của NV quản lí và khách hàng; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h2": 11, "h3": 12, "h4": 12},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
