"""Đề 16 – CineMan: khách hàng đăng kí thành viên; NV quản lí thống kê phim theo doanh thu.

Đăng kí thành viên và miền lớp phân tích giống Đề 14 nên dùng lại hình 2, 3, 5 của Đề 14 (chạy de14.py trước).
"""
import shutil
import sys
from pathlib import Path

from pttk_lib import AP, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
DE14 = ROOT.parent / "Bai lam thu - De 14" / "hinh"
for f in ("h2-lop-phan-tich.png", "h3-giao-tiep-1.png", "h5-thiet-ke-1.png"):
    shutil.copy(DE14 / f, H / f)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "CineMan",
    actors=[("kh", "Khách hàng", 150), ("nv", "NV quản lí", 640)],
    mains=[("dk", "Đăng kí\nthành viên", "kh", 200), ("tk", "Thống kê phim\ntheo doanh thu", "nv", 700)],
    subs=[("dn", "Đăng nhập", "tk", 500), ("tg", "Chọn khoảng thời\ngian thống kê", "tk", 680),
          ("sc", "Xem các suất\nchiếu của phim", "tk", 880, "extend")],
    extends=[("hd", "Xem hóa đơn bán\nvé của suất chiếu", "sc")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Thống kê phim theo doanh thu", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("sel", ":SelectStatFrm", 400), ("ms", ":MovieStatFrm", 720),
            ("ss", ":ShowtimeStatFrm", 1040), ("sb", ":ShowtimeBillFrm", 1340)],
     daos=[("msd", ":MovieStatDAO", 720), ("ssd", ":ShowtimeStatDAO", 1040), ("bd", ":BillDAO", 1340)],
     amsgs={"home": [("1: chọn menu Xem báo cáo", True)],
            "sel": [("3: chọn TK phim theo doanh thu", True)],
            "ms": [("5: chọn ngày bắt đầu, kết thúc,\nclick Thống kê", True), ("7: click một phim", True)],
            "ss": [("10: click một suất chiếu", True)],
            "sb": [("13: hiện các hóa đơn bán vé", False)]},
     fmsgs=[("home", "sel", [("2: SelectStatFrm(u)", True)]), ("sel", "ms", [("4: MovieStatFrm(u)", True)]),
            ("ms", "ss", [("8: ShowtimeStatFrm(u, ms, start, end)", True)]),
            ("ss", "sb", [("11: ShowtimeBillFrm(u, ss)", True)])],
     dmsgs=[("ms", "msd", [("6: getMovieStat(start, end)", True)]),
            ("ss", "ssd", [("9: getShowtimeStatOfMovie(\nms, start, end)", True)]),
            ("sb", "bd", [("12: getBillOfShowtime(ss)", True)])])

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnReport: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("sel", "SelectStatFrm", ["-btnMovieStat: JButton"], ["+SelectStatFrm(u: User)", AP]),
                 ("ms", "MovieStatFrm", ["-txtStart: JTextField", "-txtEnd: JTextField", "-btnStat: JButton",
                                         "-tblStat: JTable", "-list: MovieStat[]"], ["+MovieStatFrm(u: User)", AP]),
                 ("ss", "ShowtimeStatFrm", ["-stat: MovieStat", "-tblShowtime: JTable", "-list: ShowtimeStat[]"],
                  ["+ShowtimeStatFrm(u: User,", "    ms: MovieStat, start: Date,", "    end: Date)", AP]),
                 ("sb", "ShowtimeBillFrm", ["-showtime: ShowtimeStat", "-tblBill: JTable"],
                  ["+ShowtimeBillFrm(u: User,", "    ss: ShowtimeStat)"])],
          daos=[("msd", "MovieStatDAO", ["+getMovieStat(start: Date,", "    end: Date): MovieStat[]"], "ms"),
                ("ssd", "ShowtimeStatDAO", ["+getShowtimeStatOfMovie(", "    m: Movie, start: Date,",
                                            "    end: Date): ShowtimeStat[]"], "ss"),
                ("bd", "BillDAO", ["+getBillOfShowtime(s: Showtime):", "    Bill[]"], "sb")],
          ents=[("mst", "MovieStat", ["-totalTicket: int", "-totalRevenue: float"]),
                ("movie", "Movie", ["-id: int", "-title: String", "-genre: String", "-duration: int"]),
                ("sst", "ShowtimeStat", ["-totalTicket: int", "-totalRevenue: float"]),
                ("st", "Showtime", ["-id: int", "-showDate: Date", "-startTime: Time", "-movie: Movie"]),
                ("bill", "Bill", ["-id: int", "-paymentDate: Date", "-totalAmount: float", "-customer: Customer",
                                  "-tickets: Ticket[]"]),
                ("ticket", "Ticket", ["-id: int", "-showtime: Showtime", "-seat: Seat", "-price: float"])],
          ent_rels=[("mst", "movie", "gen"), ("sst", "st", "gen"), ("st", "movie"), ("bill", "ticket"),
                    ("ticket", "st")],
          note="MovieStat, ShowtimeStat kế thừa Movie, Showtime, chứa số liệu thống kê (không lưu bảng riêng). "
               "Thoi rỗng ở lớp chứa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "cineman",
                ["CustomerHomeFrm", "RegisterMemberFrm", "ManagerHomeFrm", "SelectStatFrm", "MovieStatFrm",
                 "ShowtimeStatFrm", "ShowtimeBillFrm"],
                ["DAO", "CustomerDAO", "MovieStatDAO", "ShowtimeStatDAO", "BillDAO"],
                ["User", "Customer", "Movie", "MovieStat", "Showtime", "ShowtimeStat", "Ticket", "Bill"])
deploy(H / "h8-trien-khai.png", "cineman", ["PC khách hàng", "PC nhân viên quản lí"], "cineman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=16, system="CineMan", title="Hệ thống quản lý rạp chiếu phim CineMan",
    f1="Đăng kí thành viên", f2="Thống kê phim theo doanh thu",
    intro="Hai chức năng: (1) khách hàng **đăng kí thành viên**; (2) NV quản lí **thống kê phim theo doanh thu**. "
          "Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Khách hàng, NV quản lí. «include»: các bước bắt buộc; «extend»: xem các suất chiếu và xem "
            "hóa đơn chỉ xảy ra khi NV click vào một dòng.",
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
    scen2=dict(name="Thống kê phim theo doanh thu", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Thu đã đăng nhập."),
        ("Hậu điều kiện", "Thu xem được thống kê phim, suất chiếu và hóa đơn bán vé."),
        ("Kịch bản chính", [
            "1. Thu chọn menu **Xem báo cáo**, rồi chọn **Thống kê phim theo doanh thu**.",
            "2. Giao diện thống kê hiện ra: ô ngày bắt đầu, ngày kết thúc, nút **Thống kê**, bảng kết quả.",
            "3. Thu nhập 01/11/2026 – 30/11/2026, bấm **Thống kê**.",
            "4. Hệ thống hiện bảng xếp giảm dần theo doanh thu: 1 | Lật mặt 8 | 5.200 vé | 468.000.000 đ; "
            "2 | Mai | 3.100 vé | 279.000.000 đ; 3 | Đất rừng phương Nam | 900 vé | 72.000.000 đ.",
            "5. Thu click Lật mặt 8.",
            "6. Hệ thống hiện các suất chiếu của phim: 15/11 19:00 P02 | 118 vé | 10.620.000 đ; 15/11 21:30 P02 | "
            "96 vé | 8.640.000 đ; …",
            "7. Thu click suất 15/11 19:00 P02.",
            "8. Hệ thống hiện các hóa đơn bán vé của suất: HD5521 | Mai | ghế F7, F8 | 162.000 đ; HD5530 | khách "
            "lẻ | ghế D5 | 90.000 đ; …",
        ]),
        ("Ngoại lệ", ["4.1. Không có vé bán trong khoảng thời gian: hệ thống báo, Thu chọn lại."]),
    ]),
    ent_bullets=[
        "Phim → **Movie**; phòng → **Room**; ghế → **Seat**; suất chiếu → **Showtime**; NV → **User**; "
        "khách hàng thành viên → **Customer**.",
        "Vé (suất chiếu × ghế) → **Ticket**; một lần thanh toán nhiều vé → **Bill**.",
        "Số vé, doanh thu là số liệu tính từ hóa đơn → ở pha thiết kế dùng lớp **MovieStat**, **ShowtimeStat** "
        "kế thừa Movie, Showtime, không lưu bảng riêng.",
        "Ngày bắt đầu, kết thúc → tham số. Báo cáo, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của khách hàng và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 8, "h4": 21, "h6": 21},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
