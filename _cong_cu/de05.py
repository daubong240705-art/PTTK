"""Đề 5 – LibMan: bạn đọc tìm thông tin tài liệu; NV quản lí thống kê độc giả theo số lần mượn.

Tìm tài liệu và miền lớp phân tích giống Đề 1 nên dùng lại hình 2, 3, 5 của Đề 1 (chạy de01.py trước).
"""
import shutil
import sys
from pathlib import Path

from pttk_lib import AP, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
DE01 = ROOT.parent / "Bai lam thu - De 01" / "hinh"
for f in ("h2-lop-phan-tich.png", "h3-giao-tiep-1.png", "h5-thiet-ke-1.png"):
    shutil.copy(DE01 / f, H / f)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "LibMan",
    actors=[("bd", "Bạn đọc", 150), ("nv", "NV quản lí", 640)],
    mains=[("tim", "Tìm thông tin\ntài liệu", "bd", 200),
           ("tk", "Thống kê độc giả\ntheo số lần mượn", "nv", 700)],
    subs=[("ct", "Xem chi tiết tài liệu", "tim", 200), ("dn", "Đăng nhập", "tk", 500), ("tg", "Chọn khoảng thời\ngian thống kê", "tk", 680),
          ("lan", "Xem các lần\nmượn của độc giả", "tk", 880, "extend")],
    extends=[("pm", "Xem chi tiết\nphiếu mượn", "lan")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Thống kê độc giả theo số lần mượn", "NV quản lí",
     forms=[("home", ":ManagerHomeFrm", 120), ("sel", ":SelectStatFrm", 400), ("rs", ":ReaderStatFrm", 720),
            ("rb", ":ReaderBorrowFrm", 1040), ("bsd", ":BorrowSlipDetailFrm", 1340)],
     daos=[("rsd", ":ReaderStatDAO", 720), ("bsdao", ":BorrowSlipDAO", 1040),
           ("bdd", ":BorrowedDocumentDAO", 1340)],
     amsgs={"home": [("1: chọn menu Xem báo cáo", True)],
            "sel": [("3: chọn TK độc giả theo lượt mượn", True)],
            "rs": [("5: chọn ngày bắt đầu, kết thúc,\nclick Thống kê", True), ("7: click một độc giả", True)],
            "rb": [("10: click một lần mượn", True)],
            "bsd": [("13: hiện chi tiết phiếu mượn", False)]},
     fmsgs=[("home", "sel", [("2: SelectStatFrm(u)", True)]), ("sel", "rs", [("4: ReaderStatFrm(u)", True)]),
            ("rs", "rb", [("8: ReaderBorrowFrm(u, rs, start, end)", True)]),
            ("rb", "bsd", [("11: BorrowSlipDetailFrm(u, bs)", True)])],
     dmsgs=[("rs", "rsd", [("6: getReaderStat(start, end)", True)]),
            ("rb", "bsdao", [("9: getBorrowSlipOfReader(\nrs, start, end)", True)]),
            ("bsd", "bdd", [("12: getBorrowedDocumentOfSlip(bs)", True)])])

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "ManagerHomeFrm", ["-user: User", "-btnReport: JButton"], ["+ManagerHomeFrm(u: User)", AP]),
                 ("sel", "SelectStatFrm", ["-btnReaderStat: JButton"], ["+SelectStatFrm(u: User)", AP]),
                 ("rs", "ReaderStatFrm", ["-txtStart: JTextField", "-txtEnd: JTextField", "-btnStat: JButton",
                                          "-tblStat: JTable", "-list: ReaderStat[]"],
                  ["+ReaderStatFrm(u: User)", AP]),
                 ("rb", "ReaderBorrowFrm", ["-stat: ReaderStat", "-tblBorrow: JTable", "-list: BorrowSlip[]"],
                  ["+ReaderBorrowFrm(u: User,", "    rs: ReaderStat, start: Date,", "    end: Date)", AP]),
                 ("bsd", "BorrowSlipDetailFrm", ["-slip: BorrowSlip", "-tblDocument: JTable"],
                  ["+BorrowSlipDetailFrm(u: User,", "    bs: BorrowSlip)"])],
          daos=[("rsd", "ReaderStatDAO", ["+getReaderStat(start: Date,", "    end: Date): ReaderStat[]"], "rs"),
                ("bsdao", "BorrowSlipDAO", ["+getBorrowSlipOfReader(", "    r: Reader, start: Date,",
                                            "    end: Date): BorrowSlip[]"], "rb"),
                ("bdd", "BorrowedDocumentDAO", ["+getBorrowedDocumentOfSlip(", "    bs: BorrowSlip):",
                                                "    BorrowedDocument[]"], "bsd")],
          ents=[("rst", "ReaderStat", ["-totalBorrow: int", "-totalDocument: int"]),
                ("reader", "Reader", ["-id: int", "-fullName: String", "-cardCode: String", "-phone: String"]),
                ("bs", "BorrowSlip", ["-id: int", "-borrowDate: Date", "-reader: Reader", "-user: User",
                                      "-documents: BorrowedDocument[]"]),
                ("bd", "BorrowedDocument", ["-id: int", "-document: Document", "-dueDate: Date",
                                            "-returnDate: Date"]),
                ("doc", "Document", ["-id: int", "-code: String", "-title: String", "-author: String"])],
          ent_rels=[("rst", "reader", "gen"), ("bs", "reader"), ("bs", "bd"), ("bd", "doc")],
          note="ReaderStat kế thừa Reader, chứa số lần mượn (không lưu bảng riêng). Thoi rỗng ở lớp chứa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "libman",
                ["ReaderHomeFrm", "SearchDocumentFrm", "DocumentDetailFrm", "ManagerHomeFrm", "SelectStatFrm",
                 "ReaderStatFrm", "ReaderBorrowFrm", "BorrowSlipDetailFrm"],
                ["DAO", "DocumentDAO", "ReaderStatDAO", "BorrowSlipDAO", "BorrowedDocumentDAO"],
                ["User", "Reader", "ReaderStat", "Card", "Document", "BorrowSlip", "BorrowedDocument"])
deploy(H / "h8-trien-khai.png", "libman", ["PC bạn đọc", "PC nhân viên quản lí"], "libman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=5, system="LibMan", title="Hệ thống quản lý thư viện LibMan",
    f1="Tìm thông tin tài liệu", f2="Thống kê độc giả theo số lần mượn",
    intro="Hai chức năng: (1) bạn đọc **tìm thông tin tài liệu**; (2) NV quản lí **xem thống kê độc giả theo số lần "
          "mượn**. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Bạn đọc, NV quản lí. «include»: các bước bắt buộc; «extend»: xem các lần mượn và xem phiếu "
            "mượn chỉ xảy ra khi NV click vào một dòng.",
    scen1=dict(name="Tìm thông tin tài liệu", rows=[
        ("Tác nhân", "Bạn đọc"),
        ("Tiền điều kiện", "Bạn đọc vào trang web LibMan."),
        ("Hậu điều kiện", "Bạn đọc xem được thông tin chi tiết tài liệu."),
        ("Kịch bản chính", [
            "1. Bạn đọc Minh chọn menu **Tìm tài liệu**.",
            "2. Giao diện tìm kiếm hiện ra: ô tên tài liệu, nút **Tìm**, bảng kết quả.",
            "3. Minh nhập \"cơ sở dữ liệu\", bấm **Tìm**.",
            "4. Hệ thống hiện: TL0153 Cơ sở dữ liệu (Phạm Thế Quế, 2020); TL0287 Hệ quản trị cơ sở dữ liệu "
            "(Nguyễn Kim Anh, 2019).",
            "5. Minh click TL0153.",
            "6. Hệ thống hiện chi tiết: tác giả, NXB Thông tin và Truyền thông, năm 2020, còn 4/10 cuốn.",
        ]),
        ("Ngoại lệ", ["4.1. Không có tài liệu chứa từ khóa: hệ thống báo không tìm thấy."]),
    ]),
    scen2=dict(name="Thống kê độc giả theo số lần mượn", rows=[
        ("Tác nhân", "NV quản lí"),
        ("Tiền điều kiện", "NV quản lí Hương đã đăng nhập."),
        ("Hậu điều kiện", "Hương xem được thống kê độc giả, các lần mượn và chi tiết phiếu mượn."),
        ("Kịch bản chính", [
            "1. Hương chọn menu **Xem báo cáo**, rồi chọn **Thống kê độc giả theo lượt mượn**.",
            "2. Giao diện thống kê hiện ra: ô ngày bắt đầu, ngày kết thúc, nút **Thống kê**, bảng kết quả.",
            "3. Hương nhập 01/09/2026 – 30/11/2026, bấm **Thống kê**.",
            "4. Hệ thống hiện bảng xếp giảm dần theo số lần mượn: 1 | BD2026-0158 | Trần Thị Lan | 9 lần | 21 tài "
            "liệu; 2 | BD2025-0412 | Nguyễn Văn Nam | 7 lần | 12 tài liệu; 3 | BD2026-0033 | Lê Minh | 4 lần | 5 tài "
            "liệu.",
            "5. Hương click Trần Thị Lan.",
            "6. Hệ thống hiện các lần mượn của Lan: PM1021 | 05/09/2026 | 2 tài liệu; PM1107 | 20/09/2026 | 3 tài "
            "liệu; …",
            "7. Hương click phiếu PM1021.",
            "8. Hệ thống hiện chi tiết phiếu: NV Minh, ngày mượn 05/09/2026; Giáo trình CSDL hạn 19/09, đã trả "
            "18/09; Lập trình Java hạn 19/09, đã trả 20/09.",
        ]),
        ("Ngoại lệ", ["4.1. Không có lượt mượn trong khoảng thời gian: hệ thống báo, Hương chọn lại."]),
    ]),
    ent_bullets=[
        "Bạn đọc → **Reader**; thẻ bạn đọc → **Card**; tài liệu → **Document**; NV → **User**.",
        "Phiếu mượn → **BorrowSlip**; mỗi tài liệu trong phiếu kèm hạn trả, ngày trả → **BorrowedDocument**.",
        "Số lần mượn, số tài liệu đã mượn là số liệu tính từ phiếu mượn → ở pha thiết kế dùng lớp **ReaderStat** "
        "kế thừa Reader, không lưu bảng riêng.",
        "Tên tài liệu, từ khóa, ngày bắt đầu, kết thúc → thuộc tính/tham số. Báo cáo, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của bạn đọc và NV quản lí; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 8, "h4": 13, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
