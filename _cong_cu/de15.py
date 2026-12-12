"""Đề 15 – CineMan: khách hàng tìm kiếm thông tin phim; NV quản lí lên lịch chiếu."""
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
    actors=[("kh", "Khách hàng", 150), ("nv", "NV quản lí", 640)],
    mains=[("tim", "Tìm kiếm\nthông tin phim", "kh", 200), ("lich", "Lên lịch chiếu", "nv", 700)],
    subs=[("ct", "Xem chi tiết phim", "tim", 200), ("dn", "Đăng nhập", "lich", 470),
          ("gio", "Chọn ngày và\nkhung giờ chiếu", "lich", 640), ("phong", "Tìm phòng chiếu\ncòn trống", "lich", 810),
          ("phim", "Chọn phim\nđang chiếu", "lich", 980)],
    extends=[("them", "Thêm phim mới", "phim")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("movie", 0, 0, "Movie", ["-title", "-genre", "-director", "-duration", "-releaseDate", "-description"]),
     ("st", 0, 1, "Showtime", ["-showDate", "-startTime", "-endTime", "-ticketPrice"]),
     ("room", 0, 2, "Room", ["-name", "-capacity", "-roomType"]),
     ("user", 1, 1, "User", ["-username", "-password", "-fullName", "-position"])],
    [("movie", "st", "1", "*"), ("room", "st", "1", "*"), ("user", "st", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Tìm kiếm thông tin phim", "Khách hàng",
     forms=[("home", ":CustomerHomeFrm", 140), ("s", ":SearchMovieFrm", 520), ("d", ":MovieDetailFrm", 900)],
     daos=[("md", ":MovieDAO", 520)],
     amsgs={"home": [("1: chọn menu Tìm thông tin phim", True)],
            "s": [("3: nhập tên phim, click Tìm", True), ("5: click một phim", True)],
            "d": [("7: hiện thông tin chi tiết", False)]},
     fmsgs=[("home", "s", [("2: SearchMovieFrm()", True)]), ("s", "d", [("6: MovieDetailFrm(m)", True)])],
     dmsgs=[("s", "md", [("4: searchMovie(key)", True)])])

comm(H / "h4-giao-tiep-2.png", "Lên lịch chiếu", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("ms", ":ManageShowtimeFrm", 420), ("as", ":AddShowtimeFrm", 860),
            ("am", ":AddMovieFrm", 1280)],
     daos=[("rd", ":RoomDAO", 660), ("sd", ":ShowtimeDAO", 860), ("md", ":MovieDAO", 1080)],
     amsgs={"home": [("1: chọn menu Quản lí lịch chiếu", True)],
            "ms": [("3: chọn Thêm lịch chiếu", True)],
            "as": [("6: chọn ngày, khung giờ, click Tìm phòng", True), ("8: chọn phòng còn trống", True),
                   ("9: [chưa có phim] click Thêm phim mới", True), ("13: chọn phim, click Xác nhận", True),
                   ("15: thông báo thành công", False)],
            "am": [("11: [chưa có] nhập thông tin phim,\nclick Lưu", True)]},
     fmsgs=[("home", "ms", [("2: ManageShowtimeFrm(u)", True)]), ("ms", "as", [("4: AddShowtimeFrm(u)", True)]),
            ("as", "am", [("10: [chưa có] AddMovieFrm(u)", True)])],
     dmsgs=[("as", "rd", [("7: getFreeRoom(date, slot)", True)]), ("as", "sd", [("14: addShowtime(s)", True)]),
            ("as", "md", [("5: getShowingMovie()", True)]), ("am", "md", [("12: addMovie(m)", True)])])

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "CustomerHomeFrm", ["-btnSearch: JButton"], ["+CustomerHomeFrm()", AP]),
                 ("s", "SearchMovieFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblMovie: JTable"],
                  ["+SearchMovieFrm()", AP]),
                 ("d", "MovieDetailFrm", ["-movie: Movie", "-lblTitle: JLabel", "-lblGenre: JLabel",
                                          "-lblDescription: JLabel"], ["+MovieDetailFrm(m: Movie)"])],
          daos=[("md", "MovieDAO", ["+searchMovie(key: String): Movie[]"], "s")],
          ents=[("movie", "Movie", ["-id: int", "-title: String", "-genre: String", "-director: String",
                                    "-duration: int", "-releaseDate: Date", "-description: String"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnShowtime: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("ms", "ManageShowtimeFrm", ["-btnAdd: JButton", "-btnEdit: JButton", "-btnDelete: JButton"],
                  ["+ManageShowtimeFrm(u: User)", AP]),
                 ("as", "AddShowtimeFrm", ["-txtDate: JTextField", "-cbxSlot: JComboBox", "-btnSearchRoom: JButton",
                                           "-tblRoom: JTable", "-cbxMovie: JComboBox", "-btnAddMovie: JButton",
                                           "-btnConfirm: JButton"], ["+AddShowtimeFrm(u: User)", AP]),
                 ("am", "AddMovieFrm", ["-txtTitle: JTextField", "-txtGenre: JTextField", "-txtDuration: JTextField",
                                        "-txtDirector: JTextField", "-btnSave: JButton"],
                  ["+AddMovieFrm(u: User)", AP])],
          daos=[("rd", "RoomDAO", ["+getFreeRoom(date: Date,", "    slot: String): Room[]"], "as"),
                ("sd", "ShowtimeDAO", ["+addShowtime(s: Showtime):", "    boolean"], "as"),
                ("md", "MovieDAO", ["+getShowingMovie(): Movie[]", "+addMovie(m: Movie): boolean"], "am")],
          extra_dao_links=[("as", "md")],
          ents=[("st", "Showtime", ["-id: int", "-showDate: Date", "-startTime: Time", "-endTime: Time",
                                    "-ticketPrice: float", "-movie: Movie", "-room: Room", "-user: User"]),
                ("movie", "Movie", ["-id: int", "-title: String", "-genre: String", "-duration: int"]),
                ("room", "Room", ["-id: int", "-name: String", "-capacity: int"]),
                ("user", "User", ["-id: int", "-fullName: String", "-position: String"])],
          ent_rels=[("st", "movie"), ("st", "room"), ("st", "user")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "cineman",
                ["CustomerHomeFrm", "SearchMovieFrm", "MovieDetailFrm", "ManagerHomeFrm", "ManageShowtimeFrm",
                 "AddShowtimeFrm", "AddMovieFrm"],
                ["DAO", "MovieDAO", "RoomDAO", "ShowtimeDAO"],
                ["User", "Movie", "Room", "Showtime"])
deploy(H / "h8-trien-khai.png", "cineman", ["PC khách hàng", "PC nhân viên quản lí"], "cineman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=15, system="CineMan", title="Hệ thống quản lý rạp chiếu phim CineMan",
    f1="Tìm kiếm thông tin phim", f2="Lên lịch chiếu",
    intro="Hai chức năng: (1) khách hàng **tìm kiếm thông tin phim**; (2) NV quản lí **lên lịch chiếu**. Thiết kế "
          "theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV quản lí. «include»: các bước con bắt buộc; «extend»: thêm phim mới chỉ xảy ra "
            "khi phim chưa có trong danh sách đang chiếu.",
    scen1=dict(name="Tìm kiếm thông tin phim", rows=[
        ("Tác nhân", "Khách hàng"),
        ("Tiền điều kiện", "Khách hàng vào trang web CineMan."),
        ("Hậu điều kiện", "Khách xem được thông tin chi tiết phim."),
        ("Kịch bản chính", [
            "1. Khách Long chọn menu **Tìm thông tin phim**.",
            "2. Giao diện tìm kiếm hiện ra: ô tên phim, nút **Tìm**, bảng kết quả.",
            "3. Long nhập \"lật mặt\", bấm **Tìm**.",
            "4. Hệ thống hiện: Lật mặt 7 (2024, tâm lý); Lật mặt 8 (2026, hành động).",
            "5. Long click Lật mặt 8.",
            "6. Hệ thống hiện chi tiết: đạo diễn, thể loại, thời lượng 125 phút, ngày khởi chiếu 30/04/2026, "
            "nội dung tóm tắt.",
        ]),
        ("Ngoại lệ", ["4.1. Không có phim chứa từ khóa: hệ thống báo không tìm thấy."]),
    ]),
    scen2=dict(name="Lên lịch chiếu", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Thu đã đăng nhập."),
        ("Hậu điều kiện", "Lịch chiếu mới được lưu."),
        ("Kịch bản chính", [
            "1. Thu chọn menu **Quản lí lịch chiếu**, rồi chọn **Thêm lịch chiếu**.",
            "2. Giao diện thêm lịch chiếu hiện ra: ô ngày, hộp khung giờ, nút **Tìm phòng**, bảng phòng trống, "
            "hộp phim đang chiếu, nút **Thêm phim mới**, nút **Xác nhận**.",
            "3. Thu chọn ngày 20/12/2026, khung giờ 19:00–21:30, bấm **Tìm phòng**.",
            "4. Hệ thống hiện phòng còn trống: P02 (120 ghế, 2D); P05 (80 ghế, 3D).",
            "5. Thu chọn P02; chọn phim Lật mặt 8 trong danh sách đang chiếu; giá vé 90.000 đ.",
            "6. Thu bấm **Xác nhận**; hệ thống lưu và báo thêm lịch chiếu thành công.",
        ]),
        ("Ngoại lệ", [
            "4.1. Không còn phòng trống: hệ thống báo, Thu chọn khung giờ khác.",
            "5.1. Phim chưa có: Thu bấm **Thêm phim mới**, nhập tên, thể loại, thời lượng, đạo diễn, bấm **Lưu**; "
            "phim mới hiện trong danh sách để chọn.",
        ]),
    ]),
    ent_bullets=[
        "Phim → **Movie**; phòng chiếu → **Room**; NV quản lí → **User**.",
        "Lịch chiếu (một phim chiếu ở một phòng vào một ngày, khung giờ) → **Showtime**; nó là lớp liên kết giữa "
        "Movie và Room.",
        "Khung giờ, ngày chiếu, giá vé → thuộc tính của Showtime. Menu, danh sách đang chiếu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h2": 12, "h4": 15, "h5": 8, "h6": 17},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
