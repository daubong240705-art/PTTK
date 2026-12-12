"""Đề 14 – CineMan: khách hàng đăng kí thành viên; NV bán hàng bán vé tại quầy."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "CineMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV bán hàng", 640)],
    mains=[("dk", "Đăng kí\nthành viên", "kh", 200), ("ban", "Bán vé tại quầy", "nv", 700)],
    subs=[("dn", "Đăng nhập", "ban", 470), ("tim", "Tìm phim theo tên", "ban", 640),
          ("ghe", "Chọn giờ chiếu\nvà ghế", "ban", 810), ("tt", "Thanh toán,\nin vé và hóa đơn", "ban", 980)],
    extends=[("the", "Nhập mã thẻ\nthành viên", "tt")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("movie", 0, 0, "Movie", ["-title", "-genre", "-duration", "-description"]),
     ("st", 0, 1, "Showtime", ["-showDate", "-startTime", "-ticketPrice"]),
     ("room", 0, 2, "Room", ["-name", "-capacity"]),
     ("ticket", 1, 1, "Ticket", ["-price", "-status"]),
     ("seat", 1, 2, "Seat", ["-row", "-number", "-seatType"]),
     ("cus", 2, 0, "Customer", ["-fullName", "-phone", "-email", "-cardCode", "-point"]),
     ("bill", 2, 1, "Bill", ["-paymentDate", "-discount", "-totalAmount"]),
     ("user", 2, 2, "User", ["-username", "-password", "-fullName", "-position"])],
    [("movie", "st", "1", "*"), ("room", "st", "1", "*"), ("st", "ticket", "1", "*"), ("room", "seat", "1", "*"),
     ("seat", "ticket", "1", "*"), ("ticket", "bill", "*", "1"), ("cus", "bill", "0..1", "*"),
     ("user", "bill", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Đăng kí thành viên", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("reg", ":RegisterMemberFrm", 560)],
     daos=[("cd", ":CustomerDAO", 560)],
     amsgs={"home": [("1: chọn menu Đăng kí thành viên", True)],
            "reg": [("3: nhập thông tin cá nhân,\nclick Đăng kí", True), ("5: thông báo thành công", False)]},
     fmsgs=[("home", "reg", [("2: RegisterMemberFrm()", True)])],
     dmsgs=[("reg", "cd", [("4: addCustomer(c)", True)])])

comm(H / "h4-giao-tiep-2.png", "Bán vé tại quầy", "NV bán hàng",
     forms=[("home", ":SellerHomeFrm", 120), ("sm", ":SearchMovieFrm", 400), ("ss", ":SelectShowtimeFrm", 680),
            ("se", ":SelectSeatFrm", 1000), ("bf", ":BillFrm", 1320)],
     daos=[("md", ":MovieDAO", 400), ("sd", ":ShowtimeDAO", 680), ("sed", ":SeatDAO", 900),
           ("cd", ":CustomerDAO", 1100), ("bd", ":BillDAO", 1320)],
     amsgs={"home": [("1: chọn menu Bán vé", True)],
            "sm": [("3: nhập tên phim, click Tìm", True), ("5: chọn một phim", True)],
            "ss": [("8: chọn giờ chiếu", True)],
            "se": [("11*: chọn ghế trống", True), ("12: nhập mã thẻ (nếu có),\nclick Xác nhận", True)],
            "bf": [("15: nhận tiền, click Thanh toán", True), ("17: in vé và hóa đơn", False)]},
     fmsgs=[("home", "sm", [("2: SearchMovieFrm(u)", True)]), ("sm", "ss", [("6: SelectShowtimeFrm(u, m)", True)]),
            ("ss", "se", [("9: SelectSeatFrm(u, s)", True)]), ("se", "bf", [("14: BillFrm(u, b)", True)])],
     dmsgs=[("sm", "md", [("4: searchMovie(key)", True)]), ("ss", "sd", [("7: getShowtimeOfMovie(m)", True)]),
            ("se", "sed", [("10: getFreeSeat(s)", True)]), ("se", "cd", [("13: getCustomerByCard(code)", True)]),
            ("bf", "bd", [("16: addBill(b)", True)])],
     note="Dấu *: lặp cho mỗi ghế khách mua.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "CustomerHomeFrm", ["-btnRegister: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("reg", "RegisterMemberFrm", ["-txtFullName: JTextField", "-txtPhone: JTextField",
                                               "-txtEmail: JTextField", "-txtAddress: JTextField",
                                               "-btnRegister: JButton"], ["+RegisterMemberFrm()", AP])],
          daos=[("cd", "CustomerDAO", ["+addCustomer(c: Customer): boolean"], "reg")],
          ents=[("cus", "Customer", ["-id: int", "-fullName: String", "-phone: String", "-email: String",
                                     "-address: String", "-cardCode: String", "-point: int"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "SellerHomeFrm", ["-user: User", "-btnSell: JButton"], ["+SellerHomeFrm(u: User)", AP]),
                 ("sm", "SearchMovieFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblMovie: JTable"],
                  ["+SearchMovieFrm(u: User)", AP]),
                 ("ss", "SelectShowtimeFrm", ["-movie: Movie", "-tblShowtime: JTable"],
                  ["+SelectShowtimeFrm(u: User, m: Movie)", AP]),
                 ("se", "SelectSeatFrm", ["-showtime: Showtime", "-tblSeat: JTable", "-txtCardCode: JTextField",
                                          "-btnConfirm: JButton"], ["+SelectSeatFrm(u: User, s: Showtime)", AP]),
                 ("bf", "BillFrm", ["-bill: Bill", "-tblTicket: JTable", "-btnPay: JButton"],
                  ["+BillFrm(u: User, b: Bill)", AP])],
          daos=[("md", "MovieDAO", ["+searchMovie(key: String): Movie[]"], "sm"),
                ("sd", "ShowtimeDAO", ["+getShowtimeOfMovie(m: Movie):", "    Showtime[]"], "ss"),
                ("sed", "SeatDAO", ["+getFreeSeat(s: Showtime): Seat[]"], "se"),
                ("cd", "CustomerDAO", ["+getCustomerByCard(code: String):", "    Customer"], "se"),
                ("bd", "BillDAO", ["+addBill(b: Bill): boolean"], "bf")],
          ents=[("bill", "Bill", ["-id: int", "-paymentDate: Date", "-discount: float", "-totalAmount: float",
                                  "-customer: Customer", "-user: User", "-tickets: Ticket[]"]),
                ("ticket", "Ticket", ["-id: int", "-showtime: Showtime", "-seat: Seat", "-price: float"]),
                ("st", "Showtime", ["-id: int", "-showDate: Date", "-startTime: Time", "-movie: Movie"]),
                ("movie", "Movie", ["-id: int", "-title: String", "-duration: int"]),
                ("seat", "Seat", ["-id: int", "-row: String", "-number: int"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-cardCode: String", "-point: int"])],
          ent_rels=[("bill", "ticket"), ("ticket", "st"), ("st", "movie"), ("ticket", "seat"), ("bill", "cus")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "cineman",
                ["CustomerHomeFrm", "RegisterMemberFrm", "SellerHomeFrm", "SearchMovieFrm", "SelectShowtimeFrm",
                 "SelectSeatFrm", "BillFrm"],
                ["DAO", "CustomerDAO", "MovieDAO", "ShowtimeDAO", "SeatDAO", "BillDAO"],
                ["User", "Customer", "Movie", "Room", "Showtime", "Seat", "Ticket", "Bill"])
deploy(H / "h8-trien-khai.png", "cineman", ["PC khách hàng", "PC nhân viên bán hàng"], "cineman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=14, system="CineMan", title="Hệ thống quản lý rạp chiếu phim CineMan",
    f1="Đăng kí thành viên", f2="Bán vé tại quầy",
    intro="Hai chức năng: (1) khách hàng **đăng kí thành viên**; (2) NV bán hàng **bán vé tại quầy**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV bán hàng. Khi mua vé tại quầy, khách không thao tác trên phần mềm nên chỉ NV "
            "bán hàng là tác nhân. «include»: các bước bắt buộc; «extend»: nhập mã thẻ chỉ xảy ra khi khách có thẻ "
            "thành viên.",
    scen1=dict(name="Đăng kí thành viên", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web CineMan, chưa có thẻ thành viên."),
        ("Hậu điều kiện", "Thông tin khách được lưu, khách có mã thẻ thành viên."),
        ("Kịch bản chính", [
            "1. Khách Mai chọn menu **Đăng kí thành viên**.",
            "2. Giao diện đăng kí hiện ra: ô họ tên, số điện thoại, email, địa chỉ, nút **Đăng kí**.",
            "3. Mai nhập: Trần Thị Mai, 0912345678, mai.tran@gmail.com, Thanh Xuân – Hà Nội; bấm **Đăng kí**.",
            "4. Hệ thống lưu thông tin, cấp mã thẻ TV00125 và báo đăng kí thành công.",
        ]),
        ("Ngoại lệ", ["4.1. Số điện thoại đã được đăng kí: hệ thống báo trùng, Mai nhập lại."]),
    ]),
    scen2=dict(name="Bán vé tại quầy", rows=[
        ("Tác nhân", "NV bán hàng"),
        ("Tiền điều kiện", "NV bán hàng Tuấn đã đăng nhập; khách Mai đến quầy mua vé."),
        ("Hậu điều kiện", "Vé và hóa đơn được lưu, in ra; ghế đã bán không còn trống."),
        ("Kịch bản chính", [
            "1. Tuấn chọn menu **Bán vé**; Mai muốn xem phim \"Lật mặt 8\".",
            "2. Tuấn nhập \"lật mặt\", bấm **Tìm**; hệ thống hiện Lật mặt 7, Lật mặt 8; Tuấn chọn Lật mặt 8.",
            "3. Hệ thống hiện các suất chiếu hôm nay: 14:00 P01; 19:00 P02; 21:30 P02. Tuấn chọn 19:00 P02.",
            "4. Hệ thống hiện sơ đồ ghế phòng P02, đánh dấu ghế đã bán.",
            "5. Tuấn chọn ghế trống F7, F8 theo yêu cầu của Mai.",
            "6. Mai đưa thẻ; Tuấn nhập mã TV00125, bấm **Xác nhận**.",
            "7. Hệ thống hiện hóa đơn: Lật mặt 8, 19:00 20/12/2026, P02, ghế F7, F8; 2 × 90.000 đ; giảm thành "
            "viên 10% = 18.000 đ; tổng 162.000 đ.",
            "8. Mai trả tiền; Tuấn bấm **Thanh toán**; hệ thống lưu, in 2 vé và hóa đơn.",
        ]),
        ("Ngoại lệ", ["3.1. Phim không còn suất chiếu hôm nay: hệ thống báo, Tuấn hỏi khách phim khác.",
                      "6.1. Mã thẻ không tồn tại: hệ thống báo, hóa đơn không được giảm giá."]),
    ]),
    ent_bullets=[
        "Phim → **Movie**; phòng chiếu → **Room**; ghế → **Seat** (thuộc một phòng); NV → **User**; khách hàng "
        "thành viên → **Customer** (có mã thẻ, điểm).",
        "Suất chiếu (phim × phòng × giờ) → **Showtime**.",
        "Mỗi vé gắn một suất chiếu và một ghế → **Ticket**; nhiều vé thanh toán chung một lần → **Bill**.",
        "Giờ chiếu, giá vé, giảm giá, tổng tiền → thuộc tính. Quầy, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV bán hàng; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 9, "h4": 21, "h6": 21},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
