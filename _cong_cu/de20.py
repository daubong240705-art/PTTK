"""Đề 20 – RestMan: khách hàng tìm thông tin món ăn; NV bán hàng nhận thanh toán tại bàn.

Chức năng tìm món ăn giống hệt Đề 22 nên dùng lại hình 3, 5 của Đề 22 (chạy de22.py trước).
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
    actors=[("kh", "Khách hàng", 150), ("nv", "NV bán hàng", 640)],
    mains=[("tim", "Tìm kiếm\nthông tin món ăn", "kh", 200), ("tt", "Nhận thanh toán", "nv", 700)],
    subs=[("ct", "Xem chi tiết món ăn", "tim", 200), ("dn", "Đăng nhập", "tt", 470),
          ("tb", "Tìm bàn đặt\ntheo tên khách", "tt", 640), ("xem", "Xem hóa đơn\ncác món đã gọi", "tt", 810),
          ("in", "In hóa đơn,\nnhận tiền", "tt", 980)],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("bill", 0, 1, "Bill", ["-paymentDate", "-totalAmount", "-paymentType"]),
     ("user", 0, 2, "User", ["-username", "-password", "-fullName", "-position"]),
     ("cus", 1, 0, "Customer", ["-fullName", "-phone", "-email"]),
     ("bk", 1, 1, "Booking", ["-bookingTime", "-numberOfPeople", "-status"]),
     ("table", 1, 2, "Table", ["-name", "-capacity"]),
     ("od", 2, 1, "OrderedDish", ["-quantity", "-price"]),
     ("dish", 2, 2, "Dish", ["-name", "-type", "-price"])],
    [("user", "bill", "1", "*"), ("bk", "bill", "1", "0..1"), ("cus", "bk", "1", "*"), ("table", "bk", "1", "*"),
     ("bk", "od", "1", "*"), ("dish", "od", "1", "*")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Nhận thanh toán", "NV bán hàng",
     forms=[("home", ":SellerHomeFrm", 140), ("sb", ":SearchBookingFrm", 520), ("bf", ":BillFrm", 900)],
     daos=[("bkd", ":BookingDAO", 520), ("odd", ":OrderedDishDAO", 760), ("bd", ":BillDAO", 1040)],
     amsgs={"home": [("1: chọn menu Thanh toán", True)],
            "sb": [("3: nhập tên khách, click Tìm", True), ("5: chọn bàn đúng", True)],
            "bf": [("8: click Xác nhận", True), ("10: in hóa đơn, nhận tiền", False)]},
     fmsgs=[("home", "sb", [("2: SearchBookingFrm(u)", True)]), ("sb", "bf", [("6: BillFrm(u, b)", True)])],
     dmsgs=[("sb", "bkd", [("4: searchBooking(key)", True)]),
            ("bf", "odd", [("7: getOrderedDishOfBooking(b)", True)]),
            ("bf", "bd", [("9: addBill(bill)", True)])])

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "SellerHomeFrm", ["-user: User", "-btnPayment: JButton"], ["+SellerHomeFrm(u: User)", AP]),
                 ("sb", "SearchBookingFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblBooking: JTable"],
                  ["+SearchBookingFrm(u: User)", AP]),
                 ("bf", "BillFrm", ["-bill: Bill", "-tblDish: JTable", "-lblTotal: JLabel", "-btnConfirm: JButton"],
                  ["+BillFrm(u: User, b: Booking)", AP])],
          daos=[("bkd", "BookingDAO", ["+searchBooking(key: String):", "    Booking[]"], "sb"),
                ("odd", "OrderedDishDAO", ["+getOrderedDishOfBooking(", "    b: Booking): OrderedDish[]"], "bf"),
                ("bd", "BillDAO", ["+addBill(b: Bill): boolean"], "bf")],
          ents=[("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float", "-booking: Booking",
                                  "-user: User"]),
                ("bk", "Booking", ["-id: int", "-bookingTime: Date", "-customer: Customer", "-table: Table",
                                   "-dishes: OrderedDish[]"]),
                ("od", "OrderedDish", ["-id: int", "-dish: Dish", "-quantity: int", "-price: float"]),
                ("dish", "Dish", ["-id: int", "-name: String", "-price: float"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String"]),
                ("table", "Table", ["-id: int", "-name: String"])],
          ent_rels=[("bill", "bk"), ("bk", "od"), ("od", "dish"), ("bk", "cus"), ("bk", "table")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "restman",
                ["CustomerHomeFrm", "SearchDishFrm", "DishDetailFrm", "SellerHomeFrm", "SearchBookingFrm",
                 "BillFrm"],
                ["DAO", "DishDAO", "BookingDAO", "OrderedDishDAO", "BillDAO"],
                ["User", "Customer", "Table", "Booking", "Dish", "OrderedDish", "Bill"])
deploy(H / "h8-trien-khai.png", "restman", ["PC khách hàng", "PC nhân viên bán hàng"], "restman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=20, system="RestMan", title="Hệ thống quản lý nhà hàng RestMan",
    f1="Tìm kiếm thông tin món ăn", f2="Nhận thanh toán",
    intro="Hai chức năng: (1) khách hàng **tìm kiếm thông tin món ăn**; (2) NV bán hàng **nhận thanh toán** tại bàn. "
          "Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV bán hàng. Khi thanh toán, khách chỉ trả tiền nên không là tác nhân của ca này. "
            "«include»: các bước con bắt buộc của ca sử dụng chính.",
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
    scen2=dict(name="Nhận thanh toán", rows=[
        ("Tác nhân", "NV bán hàng"),
        ("Tiền điều kiện", "NV bán hàng Tú đã đăng nhập; khách Bình ở bàn B12 yêu cầu thanh toán."),
        ("Hậu điều kiện", "Hóa đơn được lưu và in; bàn chuyển trạng thái đã thanh toán."),
        ("Kịch bản chính", [
            "1. Tú chọn menu **Thanh toán**.",
            "2. Giao diện tìm bàn đặt hiện ra: ô tên khách, nút **Tìm**, bảng kết quả.",
            "3. Tú nhập \"Bình\", bấm **Tìm**; hệ thống hiện: Lê Văn Bình – B12 – 19:00 24/12/2026; Trần Bình – "
            "B03 – 11:30 24/12/2026.",
            "4. Tú chọn dòng Lê Văn Bình – B12.",
            "5. Hệ thống hiện hóa đơn: Gà hấp lá chanh 1 × 220.000 = 220.000 đ; Canh chua cá lóc 1 × 150.000 = "
            "150.000 đ; Trà đá 6 × 5.000 = 30.000 đ; tổng 400.000 đ.",
            "6. Tú bấm **Xác nhận**; hệ thống lưu hóa đơn và in.",
            "7. Tú đưa hóa đơn cho Bình và nhận 400.000 đ.",
        ]),
        ("Ngoại lệ", ["3.1. Không tìm thấy bàn đặt theo tên: Tú hỏi lại tên hoặc số điện thoại khách."]),
    ]),
    ent_bullets=[
        "Món ăn → **Dish**; khách hàng → **Customer**; bàn → **Table**; NV bán hàng → **User**.",
        "Lần đặt bàn/ngồi bàn của khách → **Booking**; món đã gọi kèm số lượng, giá → **OrderedDish**.",
        "Hóa đơn thanh toán (mỗi Booking có tối đa một hóa đơn) → **Bill**.",
        "Đơn giá, thành tiền, tổng tiền → thuộc tính. Menu, quầy → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV bán hàng; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 12, "h4": 13},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
