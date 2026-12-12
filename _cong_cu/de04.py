"""Đề 4 – LibMan: bạn đọc đăng kí làm thẻ bạn đọc; NV quản lí thống kê tài liệu theo số lần mượn.

Đăng kí thẻ và miền lớp phân tích giống Đề 2 nên dùng lại hình 2, 3, 5 của Đề 2 (chạy de02.py trước).
"""
import shutil
import sys
from pathlib import Path

from pttk_lib import AP, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
DE02 = ROOT.parent / "Bai lam thu - De 02" / "hinh"
for f in ("h2-lop-phan-tich.png", "h3-giao-tiep-1.png", "h5-thiet-ke-1.png"):
    shutil.copy(DE02 / f, H / f)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "LibMan",
    actors=[("bd", "Bạn đọc", 150), ("nv", "NV quản lí", 640)],
    mains=[("dk", "Đăng kí làm\nthẻ bạn đọc", "bd", 200),
           ("tk", "Thống kê tài liệu\ntheo số lần mượn", "nv", 700)],
    subs=[("dn", "Đăng nhập", "tk", 500), ("tg", "Chọn khoảng thời\ngian thống kê", "tk", 680),
          ("lan", "Xem các lần\nmượn tài liệu", "tk", 880, "extend")],
    extends=[("pm", "Xem chi tiết\nphiếu mượn", "lan")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Thống kê tài liệu theo số lần mượn", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("sel", ":SelectStatFrm", 400), ("ds", ":DocumentStatFrm", 720),
            ("db", ":DocumentBorrowFrm", 1040), ("bsd", ":BorrowSlipDetailFrm", 1340)],
     daos=[("dsd", ":DocumentStatDAO", 720), ("bsdao", ":BorrowSlipDAO", 1040),
           ("bdd", ":BorrowedDocumentDAO", 1340)],
     amsgs={"home": [("1: chọn menu Xem báo cáo", True)],
            "sel": [("3: chọn TK tài liệu theo lượt mượn", True)],
            "ds": [("5: chọn ngày bắt đầu, kết thúc,\nclick Thống kê", True), ("7: click một tài liệu", True)],
            "db": [("10: click một lần mượn", True)],
            "bsd": [("13: hiện chi tiết phiếu mượn", False)]},
     fmsgs=[("home", "sel", [("2: SelectStatFrm(u)", True)]), ("sel", "ds", [("4: DocumentStatFrm(u)", True)]),
            ("ds", "db", [("8: DocumentBorrowFrm(u, ds, start, end)", True)]),
            ("db", "bsd", [("11: BorrowSlipDetailFrm(u, bs)", True)])],
     dmsgs=[("ds", "dsd", [("6: getDocumentStat(start, end)", True)]),
            ("db", "bsdao", [("9: getBorrowSlipOfDocument(\nds, start, end)", True)]),
            ("bsd", "bdd", [("12: getBorrowedDocumentOfSlip(bs)", True)])])

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnReport: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("sel", "SelectStatFrm", ["-btnDocumentStat: JButton"], ["+SelectStatFrm(u: User)", AP]),
                 ("ds", "DocumentStatFrm", ["-txtStart: JTextField", "-txtEnd: JTextField", "-btnStat: JButton",
                                            "-tblStat: JTable", "-list: DocumentStat[]"],
                  ["+DocumentStatFrm(u: User)", AP]),
                 ("db", "DocumentBorrowFrm", ["-stat: DocumentStat", "-tblBorrow: JTable", "-list: BorrowSlip[]"],
                  ["+DocumentBorrowFrm(u: User,", "    ds: DocumentStat, start: Date,", "    end: Date)", AP]),
                 ("bsd", "BorrowSlipDetailFrm", ["-slip: BorrowSlip", "-tblDocument: JTable"],
                  ["+BorrowSlipDetailFrm(u: User,", "    bs: BorrowSlip)"])],
          daos=[("dsd", "DocumentStatDAO", ["+getDocumentStat(start: Date,", "    end: Date): DocumentStat[]"], "ds"),
                ("bsdao", "BorrowSlipDAO", ["+getBorrowSlipOfDocument(", "    d: Document, start: Date,",
                                            "    end: Date): BorrowSlip[]"], "db"),
                ("bdd", "BorrowedDocumentDAO", ["+getBorrowedDocumentOfSlip(", "    bs: BorrowSlip):",
                                                "    BorrowedDocument[]"], "bsd")],
          ents=[("dst", "DocumentStat", ["-totalBorrow: int"]),
                ("doc", "Document", ["-id: int", "-code: String", "-title: String", "-author: String"]),
                ("bd", "BorrowedDocument", ["-id: int", "-document: Document", "-dueDate: Date",
                                            "-returnDate: Date"]),
                ("bs", "BorrowSlip", ["-id: int", "-borrowDate: Date", "-reader: Reader", "-user: User",
                                      "-documents: BorrowedDocument[]"]),
                ("reader", "Reader", ["-id: int", "-fullName: String", "-cardCode: String"])],
          ent_rels=[("dst", "doc", "gen"), ("bd", "doc"), ("bs", "bd"), ("bs", "reader")],
          note="DocumentStat kế thừa Document, chứa số lần mượn (không lưu bảng riêng). Thoi rỗng ở lớp chứa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "libman",
                ["ReaderHomeFrm", "RegisterCardFrm", "ManagerHomeFrm", "SelectStatFrm", "DocumentStatFrm",
                 "DocumentBorrowFrm", "BorrowSlipDetailFrm"],
                ["DAO", "ReaderDAO", "DocumentStatDAO", "BorrowSlipDAO", "BorrowedDocumentDAO"],
                ["User", "Reader", "Card", "Document", "DocumentStat", "BorrowSlip", "BorrowedDocument"])
deploy(H / "h8-trien-khai.png", "libman", ["PC bạn đọc", "PC nhân viên quản lí"], "libman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=4, system="LibMan", title="Hệ thống quản lý thư viện LibMan",
    f1="Đăng kí làm thẻ bạn đọc", f2="Thống kê tài liệu theo số lần mượn",
    intro="Hai chức năng: (1) bạn đọc **đăng kí làm thẻ bạn đọc** trực tuyến; (2) NV quản lí **thống kê tài liệu theo "
          "số lần mượn**. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực "
          "thể.",
    uc_para="Tác nhân: Bạn đọc, NV quản lí. «include»: các bước bắt buộc; «extend»: xem các lần mượn và xem phiếu "
            "mượn chỉ xảy ra khi NV click vào một dòng.",
    scen1=dict(name="Đăng kí làm thẻ bạn đọc", rows=[
        ("Tác nhân", "Bạn đọc"),
        ("Tiền điều kiện", "Bạn đọc vào trang web LibMan."),
        ("Hậu điều kiện", "Thông tin bạn đọc và thẻ được lưu."),
        ("Kịch bản chính", [
            "1. Sinh viên Lan chọn menu **Đăng kí thẻ bạn đọc**.",
            "2. Giao diện đăng kí hiện ra: họ tên, ngày sinh, địa chỉ, điện thoại, email, loại thẻ, nút **Thêm**.",
            "3. Lan nhập: Trần Thị Lan, 02/05/2005, Hà Đông, 0977 888 999, lan@gmail.com, loại thẻ sinh viên; "
            "bấm **Thêm**.",
            "4. Hệ thống lưu bạn đọc, cấp mã thẻ BD2026-0158, hạn đến 31/12/2027 và báo đăng kí thành công.",
        ]),
        ("Ngoại lệ", ["3.1. Số điện thoại hoặc email đã đăng kí: hệ thống báo trùng, Lan nhập lại."]),
    ]),
    scen2=dict(name="Thống kê tài liệu theo số lần mượn", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hương đã đăng nhập."),
        ("Hậu điều kiện", "Hương xem được thống kê tài liệu, các lần mượn và chi tiết phiếu mượn."),
        ("Kịch bản chính", [
            "1. Hương chọn menu **Xem báo cáo**, rồi chọn **Thống kê tài liệu theo lượt mượn**.",
            "2. Giao diện thống kê hiện ra: ô ngày bắt đầu, ngày kết thúc, nút **Thống kê**, bảng kết quả.",
            "3. Hương nhập 01/09/2026 – 30/11/2026, bấm **Thống kê**.",
            "4. Hệ thống hiện bảng xếp giảm dần theo số lần mượn: 1 | GT001 | Giáo trình CSDL | 42 lần; 2 | GT015 | "
            "Lập trình Java | 37 lần; 3 | TC003 | Tạp chí Tin học số 5 | 12 lần.",
            "5. Hương click Giáo trình CSDL.",
            "6. Hệ thống hiện các lần mượn: PM1021 | 05/09/2026 | Trần Thị Lan; PM1088 | 12/09/2026 | Nguyễn Văn "
            "Nam; …",
            "7. Hương click phiếu PM1021.",
            "8. Hệ thống hiện chi tiết phiếu: bạn đọc Trần Thị Lan, thẻ BD2026-0158, NV Minh, ngày mượn 05/09/2026; "
            "Giáo trình CSDL hạn 19/09, đã trả 18/09; Lập trình Java hạn 19/09, đã trả 20/09.",
        ]),
        ("Ngoại lệ", ["4.1. Không có lượt mượn trong khoảng thời gian: hệ thống báo, Hương chọn lại."]),
    ]),
    ent_bullets=[
        "Bạn đọc → **Reader**; thẻ bạn đọc → **Card**; tài liệu → **Document**; NV → **User**.",
        "Phiếu mượn → **BorrowSlip**; mỗi tài liệu trong phiếu kèm hạn trả, ngày trả → **BorrowedDocument**; "
        "phiếu trả → **ReturnSlip**.",
        "Số lần mượn là số liệu tính từ phiếu mượn → ở pha thiết kế dùng lớp **DocumentStat** kế thừa Document, "
        "không lưu bảng riêng.",
        "Ngày bắt đầu, kết thúc → tham số. Báo cáo, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của bạn đọc và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 8, "h4": 13, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
