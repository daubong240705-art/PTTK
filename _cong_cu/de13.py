"""Đề 13 – CineMan: NV quản lí thêm thông tin phim; khách hàng mua vé trực tuyến."""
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
    actors=[("nv", "NV quản lí", 150), ("kh", "Khách hàng", 640)],
    mains=[("them", "Thêm thông tin\nphim", "nv", 200), ("mua", "Mua vé trực tuyến", "kh", 700)],
    subs=[("dn", "Đăng nhập", "them", 200), ("phim", "Chọn phim\ntừ danh sách", "mua", 470),
          ("gio", "Chọn giờ xem", "mua", 640), ("ghe", "Chọn ghế", "mua", 810),
          ("tt", "Thanh toán,\nin vé và hóa đơn", "mua", 980)],
    extends=[("the", "Nhập mã thẻ\nthành viên", "tt")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("movie", 0, 0, "Movie", ["-title", "-genre", "-director", "-duration", "-releaseDate", "-description"]),
     ("st", 0, 1, "Showtime", ["-showDate", "-startTime", "-ticketPrice"]),
     ("room", 0, 2, "Room", ["-name", "-capacity"]),
     ("ticket", 1, 1, "Ticket", ["-price", "-status"]),
     ("seat", 1, 2, "Seat", ["-row", "-number", "-seatType"]),
     ("cus", 2, 0, "Customer", ["-fullName", "-phone", "-email", "-cardCode", "-point"]),
     ("bill", 2, 1, "Bill", ["-paymentDate", "-paymentType", "-discount", "-totalAmount"]),
     ("user", 2, 2, "User", ["-username", "-password", "-fullName", "-position"])],
    [("movie", "st", "1", "*"), ("room", "st", "1", "*"), ("st", "ticket", "1", "*"), ("room", "seat", "1", "*"),
     ("seat", "ticket", "1", "*"), ("ticket", "bill", "*", "1"), ("cus", "bill", "0..1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Thêm thông tin phim", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 140), ("mm", ":ManageMovieFrm", 480), ("am", ":AddMovieFrm", 820)],
     daos=[("md", ":MovieDAO", 820)],
     amsgs={"home": [("1: chọn menu Quản lí phim", True)],
            "mm": [("3: chọn Thêm phim", True)],
            "am": [("5: nhập thông tin phim, click Thêm", True), ("7: thông báo thành công", False)]},
     fmsgs=[("home", "mm", [("2: ManageMovieFrm(u)", True)]), ("mm", "am", [("4: AddMovieFrm(u)", True)])],
     dmsgs=[("am", "md", [("6: addMovie(m)", True)])])

comm(H / "h4-giao-tiep-2.png", "Mua vé trực tuyến", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 120), ("sm", ":SelectMovieFrm", 400), ("ss", ":SelectShowtimeFrm", 680),
            ("se", ":SelectSeatFrm", 1000), ("pf", ":PaymentFrm", 1320)],
     daos=[("md", ":MovieDAO", 400), ("sd", ":ShowtimeDAO", 680), ("sed", ":SeatDAO", 900),
           ("cd", ":CustomerDAO", 1100), ("bd", ":BillDAO", 1320)],
     amsgs={"home": [("1: chọn menu Mua vé", True)],
            "sm": [("4: chọn một phim", True)],
            "ss": [("7: chọn giờ xem", True)],
            "se": [("10*: chọn ghế trống", True), ("11: nhập mã thẻ (nếu có),\nclick Xác nhận", True)],
            "pf": [("14: chọn hình thức thanh toán,\nclick Thanh toán", True), ("16: in vé và hóa đơn", False)]},
     fmsgs=[("home", "sm", [("2: SelectMovieFrm()", True)]), ("sm", "ss", [("5: SelectShowtimeFrm(m)", True)]),
            ("ss", "se", [("8: SelectSeatFrm(s)", True)]), ("se", "pf", [("13: PaymentFrm(b)", True)])],
     dmsgs=[("sm", "md", [("3: getMovieNowShowing()", True)]), ("ss", "sd", [("6: getShowtimeOfMovie(m)", True)]),
            ("se", "sed", [("9: getFreeSeat(s)", True)]), ("se", "cd", [("12: getCustomerByCard(code)", True)]),
            ("pf", "bd", [("15: addBill(b)", True)])],
     note="Dấu *: lặp cho mỗi ghế khách chọn.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnManageMovie: JButton"],
                  ["+ManagerHomeFrm(u: User)", AP]),
                 ("mm", "ManageMovieFrm", ["-btnAdd: JButton", "-btnEdit: JButton", "-btnDelete: JButton"],
                  ["+ManageMovieFrm(u: User)", AP]),
                 ("am", "AddMovieFrm", ["-txtTitle: JTextField", "-cbxGenre: JComboBox", "-txtDirector: JTextField",
                                        "-txtDuration: JTextField", "-txtReleaseDate: JTextField",
                                        "-txtDescription: JTextArea", "-btnAdd: JButton"],
                  ["+AddMovieFrm(u: User)", AP])],
          daos=[("md", "MovieDAO", ["+addMovie(m: Movie): boolean"], "am")],
          ents=[("movie", "Movie", ["-id: int", "-title: String", "-genre: String", "-director: String",
                                    "-duration: int", "-releaseDate: Date", "-description: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "CustomerHomeFrm", ["-btnBuyTicket: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("sm", "SelectMovieFrm", ["-tblMovie: JTable"], ["+SelectMovieFrm()", AP]),
                 ("ss", "SelectShowtimeFrm", ["-movie: Movie", "-tblShowtime: JTable"],
                  ["+SelectShowtimeFrm(m: Movie)", AP]),
                 ("se", "SelectSeatFrm", ["-showtime: Showtime", "-tblSeat: JTable", "-txtCardCode: JTextField",
                                          "-btnConfirm: JButton"], ["+SelectSeatFrm(s: Showtime)", AP]),
                 ("pf", "PaymentFrm", ["-bill: Bill", "-tblTicket: JTable", "-cbxPayType: JComboBox",
                                       "-btnPay: JButton"], ["+PaymentFrm(b: Bill)", AP])],
          daos=[("md", "MovieDAO", ["+getMovieNowShowing(): Movie[]"], "sm"),
                ("sd", "ShowtimeDAO", ["+getShowtimeOfMovie(m: Movie):", "    Showtime[]"], "ss"),
                ("sed", "SeatDAO", ["+getFreeSeat(s: Showtime): Seat[]"], "se"),
                ("cd", "CustomerDAO", ["+getCustomerByCard(code: String):", "    Customer"], "se"),
                ("bd", "BillDAO", ["+addBill(b: Bill): boolean"], "pf")],
          ents=[("bill", "Bill", ["-id: int", "-paymentDate: Date", "-paymentType: String", "-discount: float",
                                  "-totalAmount: float", "-customer: Customer", "-tickets: Ticket[]"]),
                ("ticket", "Ticket", ["-id: int", "-showtime: Showtime", "-seat: Seat", "-price: float"]),
                ("st", "Showtime", ["-id: int", "-showDate: Date", "-startTime: Time", "-movie: Movie"]),
                ("movie", "Movie", ["-id: int", "-title: String", "-duration: int"]),
                ("seat", "Seat", ["-id: int", "-row: String", "-number: int"]),
                ("cus", "Customer", ["-id: int", "-fullName: String", "-cardCode: String", "-point: int"])],
          ent_rels=[("bill", "ticket"), ("ticket", "st"), ("st", "movie"), ("ticket", "seat"), ("bill", "cus")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "cineman",
                ["ManagerHomeFrm", "ManageMovieFrm", "AddMovieFrm", "CustomerHomeFrm", "SelectMovieFrm",
                 "SelectShowtimeFrm", "SelectSeatFrm", "PaymentFrm"],
                ["DAO", "MovieDAO", "ShowtimeDAO", "SeatDAO", "CustomerDAO", "BillDAO"],
                ["User", "Customer", "Movie", "Room", "Showtime", "Seat", "Ticket", "Bill"])
deploy(H / "h8-trien-khai.png", "cineman", ["PC nhân viên quản lí", "PC/điện thoại khách hàng"],
       "cineman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=13, system="CineMan", title="Hệ thống quản lý rạp chiếu phim CineMan",
    f1="Thêm thông tin phim", f2="Mua vé trực tuyến",
    intro="Hai chức năng: (1) NV quản lí **thêm thông tin phim**; (2) khách hàng **mua vé trực tuyến**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: NV quản lí, Khách hàng. «include»: các bước bắt buộc của ca sử dụng chính; «extend»: nhập "
            "mã thẻ thành viên chỉ xảy ra khi khách có thẻ.",
    scen1=dict(name="Thêm thông tin phim", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hùng đã đăng nhập."),
        ("Hậu điều kiện", "Phim mới được lưu vào hệ thống."),
        ("Kịch bản chính", [
            "1. Hùng chọn menu **Quản lí phim**.",
            "2. Giao diện quản lí phim hiện ra với các nút **Thêm**, **Sửa**, **Xóa**; Hùng chọn **Thêm**.",
            "3. Giao diện thêm phim hiện ra: ô tên phim, hộp thể loại, ô đạo diễn, thời lượng, ngày khởi chiếu, mô "
            "tả, nút **Thêm**.",
            "4. Hùng nhập: Lật mặt 8, hành động, Lý Hải, 132 phút, 20/12/2026, \"phần 8 của loạt phim Lật mặt\"; "
            "bấm **Thêm**.",
            "5. Hệ thống lưu phim và báo thêm thành công.",
        ]),
        ("Ngoại lệ", ["5.1. Phim cùng tên và ngày khởi chiếu đã có: hệ thống báo trùng, Hùng kiểm tra lại."]),
    ]),
    scen2=dict(name="Mua vé trực tuyến", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng Mai vào trang web CineMan."),
        ("Hậu điều kiện", "Vé và hóa đơn được lưu; ghế đã mua không còn trống; Mai nhận vé và hóa đơn."),
        ("Kịch bản chính", [
            "1. Mai chọn menu **Mua vé**.",
            "2. Hệ thống hiện danh sách phim đang chiếu: Lật mặt 8; Thám tử Kiên; Doraemon 2026.",
            "3. Mai chọn Lật mặt 8; hệ thống hiện các suất ngày 20/12/2026: 14:00 P01; 19:00 P02; 21:30 P02.",
            "4. Mai chọn 19:00 P02; hệ thống hiện sơ đồ ghế phòng P02, đánh dấu ghế đã bán.",
            "5. Mai chọn ghế trống F7, rồi F8.",
            "6. Mai nhập mã thẻ TV00125, bấm **Xác nhận**.",
            "7. Hệ thống hiện hóa đơn: Lật mặt 8, 19:00 20/12/2026, P02, ghế F7, F8; 2 × 90.000 đ; giảm thành "
            "viên 10% = 18.000 đ; tổng 162.000 đ.",
            "8. Mai chọn thanh toán qua ví điện tử, bấm **Thanh toán**.",
            "9. Hệ thống lưu hóa đơn, xuất 2 vé (mã QR) và hóa đơn để Mai tải về/in.",
        ]),
        ("Ngoại lệ", ["5.1. Ghế F8 vừa được người khác mua: hệ thống báo, Mai chọn ghế F9.",
                      "6.1. Mã thẻ không tồn tại: hệ thống báo, hóa đơn không được giảm giá."]),
    ]),
    ent_bullets=[
        "Phim → **Movie**; phòng chiếu → **Room**; ghế → **Seat** (thuộc một phòng); NV quản lí → **User**; khách "
        "hàng thành viên → **Customer** (có mã thẻ, điểm).",
        "Suất chiếu (phim × phòng × giờ) → **Showtime**.",
        "Mỗi vé gắn một suất chiếu và một ghế → **Ticket**; nhiều vé thanh toán chung một lần → **Bill** (mua trực "
        "tuyến nên không có NV bán hàng).",
        "Thể loại, thời lượng, giờ chiếu, giá vé, hình thức thanh toán, tổng tiền → thuộc tính. Menu, ví điện tử → "
        "không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của NV quản lí và khách hàng; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 8, "h4": 13, "h5": 7, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
