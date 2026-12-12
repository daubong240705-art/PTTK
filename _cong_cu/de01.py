"""Đề 1 – LibMan: bạn đọc tìm thông tin tài liệu; NV thư viện cho bạn đọc mượn tài liệu."""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "LibMan",
    actors=[("bd", "Bạn đọc", 150), ("nv", "NV thư viện", 640)],
    mains=[("tim", "Tìm thông tin\ntài liệu", "bd", 200), ("muon", "Cho mượn tài liệu", "nv", 700)],
    subs=[("ct", "Xem chi tiết tài liệu", "tim", 200), ("dn", "Đăng nhập", "muon", 470),
          ("tbd", "Tìm bạn đọc\ntheo mã thẻ", "muon", 640), ("ttl", "Thêm tài liệu mượn\n(quét mã)", "muon", 810),
          ("in", "In phiếu mượn", "muon", 980)],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("reader", 0, 0, "Reader", ["-fullName", "-birthday", "-address", "-phone"]),
     ("bs", 0, 1, "BorrowSlip", ["-borrowDate", "-note"]),
     ("user", 0, 2, "User", ["-username", "-password", "-fullName", "-position"]),
     ("card", 1, 0, "Card", ["-cardCode", "-cardType", "-issueDate", "-expiryDate"]),
     ("bd", 1, 1, "BorrowedDocument", ["-dueDate", "-returnDate", "-note"]),
     ("doc", 1, 2, "Document", ["-code", "-title", "-author", "-publisher", "-year", "-quantity"])],
    [("reader", "bs", "1", "*"), ("user", "bs", "1", "*"), ("reader", "card", "1", "1"),
     ("bs", "bd", "1", "*"), ("doc", "bd", "1", "*")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Tìm thông tin tài liệu", "Bạn đọc",
     forms=[("home", ":ReaderHomeFrm", 140), ("s", ":SearchDocumentFrm", 520), ("d", ":DocumentDetailFrm", 900)],
     daos=[("dd", ":DocumentDAO", 520)],
     amsgs={"home": [("1: chọn menu Tìm tài liệu", True)],
            "s": [("3: nhập tên tài liệu, click Tìm", True), ("5: click một tài liệu", True)],
            "d": [("7: hiện thông tin chi tiết", False)]},
     fmsgs=[("home", "s", [("2: SearchDocumentFrm()", True)]), ("s", "d", [("6: DocumentDetailFrm(d)", True)])],
     dmsgs=[("s", "dd", [("4: searchDocument(key)", True)])])

comm(H / "h4-giao-tiep-2.png", "Cho mượn tài liệu", "NV thư viện",
     forms=[("home", ":LibrarianHomeFrm", 120), ("sr", ":SearchReaderFrm", 480), ("bf", ":BorrowFrm", 880),
            ("slip", ":BorrowSlipFrm", 1260)],
     daos=[("rd", ":ReaderDAO", 480), ("dd", ":DocumentDAO", 880), ("bsd", ":BorrowSlipDAO", 1260)],
     amsgs={"home": [("1: chọn menu Cho mượn tài liệu", True)],
            "sr": [("3: quét thẻ (hoặc nhập mã thẻ),\nclick Tìm", True)],
            "bf": [("6*: quét mã tài liệu (hoặc nhập mã),\nclick Thêm", True), ("8: click Submit", True)],
            "slip": [("10: click Xác nhận", True), ("12: in phiếu mượn", False)]},
     fmsgs=[("home", "sr", [("2: SearchReaderFrm(u)", True)]), ("sr", "bf", [("5: BorrowFrm(u, r)", True)]),
            ("bf", "slip", [("9: BorrowSlipFrm(u, bs)", True)])],
     dmsgs=[("sr", "rd", [("4: getReaderByCard(code)", True)]),
            ("bf", "dd", [("7*: getDocumentByCode(code)", True)]),
            ("slip", "bsd", [("11: addBorrowSlip(bs)", True)])],
     note="Dấu *: lặp cho mỗi tài liệu bạn đọc mượn.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "ReaderHomeFrm", ["-btnSearch: JButton"], ["+ReaderHomeFrm()", AP]),
                 ("s", "SearchDocumentFrm", ["-txtKey: JTextField", "-btnSearch: JButton", "-tblDocument: JTable"],
                  ["+SearchDocumentFrm()", AP]),
                 ("d", "DocumentDetailFrm", ["-document: Document", "-lblTitle: JLabel", "-lblAuthor: JLabel",
                                             "-lblQuantity: JLabel"], ["+DocumentDetailFrm(d: Document)"])],
          daos=[("dd", "DocumentDAO", ["+searchDocument(key: String):", "    Document[]"], "s")],
          ents=[("doc", "Document", ["-id: int", "-code: String", "-title: String", "-author: String",
                                     "-publisher: String", "-year: int", "-quantity: int"])],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "LibrarianHomeFrm", ["-user: User", "-btnBorrow: JButton"],
                  ["+LibrarianHomeFrm(u: User)", AP]),
                 ("sr", "SearchReaderFrm", ["-txtCardCode: JTextField", "-btnSearch: JButton"],
                  ["+SearchReaderFrm(u: User)", AP]),
                 ("bf", "BorrowFrm", ["-reader: Reader", "-txtCode: JTextField", "-btnAdd: JButton",
                                      "-tblBorrow: JTable", "-btnSubmit: JButton"],
                  ["+BorrowFrm(u: User, r: Reader)", AP]),
                 ("slip", "BorrowSlipFrm", ["-slip: BorrowSlip", "-tblDetail: JTable", "-btnConfirm: JButton"],
                  ["+BorrowSlipFrm(u: User,", "    bs: BorrowSlip)", AP])],
          daos=[("rd", "ReaderDAO", ["+getReaderByCard(code: String):", "    Reader"], "sr"),
                ("dd", "DocumentDAO", ["+getDocumentByCode(code: String):", "    Document"], "bf"),
                ("bsd", "BorrowSlipDAO", ["+addBorrowSlip(bs: BorrowSlip):", "    boolean"], "slip")],
          ents=[("bs", "BorrowSlip", ["-id: int", "-borrowDate: Date", "-reader: Reader", "-user: User",
                                      "-list: BorrowedDocument[]"]),
                ("bd", "BorrowedDocument", ["-id: int", "-document: Document", "-dueDate: Date"]),
                ("doc", "Document", ["-id: int", "-code: String", "-title: String", "-quantity: int"]),
                ("reader", "Reader", ["-id: int", "-fullName: String", "-card: Card"]),
                ("card", "Card", ["-id: int", "-cardCode: String", "-expiryDate: Date"]),
                ("user", "User", ["-id: int", "-fullName: String", "-position: String"])],
          ent_rels=[("bs", "bd"), ("bd", "doc"), ("reader", "card"), ("bs", "reader"), ("bs", "user")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "libman",
                ["ReaderHomeFrm", "SearchDocumentFrm", "DocumentDetailFrm", "LibrarianHomeFrm", "SearchReaderFrm",
                 "BorrowFrm", "BorrowSlipFrm"],
                ["DAO", "DocumentDAO", "ReaderDAO", "BorrowSlipDAO"],
                ["User", "Reader", "Card", "Document", "BorrowSlip", "BorrowedDocument"])
deploy(H / "h8-trien-khai.png", "libman", ["PC bạn đọc", "PC nhân viên thư viện"], "libman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=1, system="LibMan", title="Hệ thống quản lý thư viện LibMan",
    f1="Tìm thông tin tài liệu", f2="Cho mượn tài liệu",
    intro="Hai chức năng: (1) bạn đọc **tìm thông tin tài liệu**; (2) NV thư viện **cho bạn đọc mượn tài liệu**. "
          "Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Bạn đọc, NV thư viện. Khi mượn, bạn đọc chỉ đưa thẻ và tài liệu, không thao tác trên phần "
            "mềm nên chỉ NV thư viện là tác nhân. «include»: các bước con bắt buộc.",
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
    scen2=dict(name="Cho mượn tài liệu", rows=[
        ("Tác nhân", "NV thư viện"),
        ("Tiền điều kiện", "NV thư viện Thảo đã đăng nhập; bạn đọc Minh mang thẻ và tài liệu đến quầy."),
        ("Hậu điều kiện", "Phiếu mượn được lưu và in; số lượng còn của tài liệu giảm."),
        ("Kịch bản chính", [
            "1. Thảo chọn menu **Cho mượn tài liệu**.",
            "2. Thảo quét thẻ BD2024-031; hệ thống hiện bạn đọc Nguyễn Văn Minh, thẻ còn hạn đến 30/06/2027.",
            "3. Giao diện mượn hiện ra: ô mã tài liệu, nút **Thêm**, bảng tài liệu mượn, nút **Submit**.",
            "4. Thảo quét TL0153; hệ thống thêm \"Cơ sở dữ liệu\" vào bảng, hạn trả 26/12/2026.",
            "5. Thảo quét TL0412; hệ thống thêm \"Lập trình Java\" vào bảng.",
            "6. Thảo bấm **Submit**; hệ thống hiện phiếu mượn: bạn đọc Minh, 2 tài liệu, ngày mượn 12/12/2026.",
            "7. Thảo bấm **Xác nhận**; hệ thống lưu và in phiếu mượn, Thảo đưa phiếu cho Minh.",
        ]),
        ("Ngoại lệ", ["2.1. Thẻ hết hạn: hệ thống báo, không cho mượn.",
                      "4.1. Tài liệu đã hết bản để mượn: hệ thống báo, không thêm vào phiếu."]),
    ]),
    ent_bullets=[
        "Bạn đọc → **Reader**; thẻ bạn đọc → **Card** (1-1 với Reader); NV thư viện → **User**; tài liệu → "
        "**Document**.",
        "Phiếu mượn → **BorrowSlip**; một phiếu có nhiều tài liệu, mỗi dòng có hạn trả → **BorrowedDocument**.",
        "Mã thẻ, mã tài liệu, ngày mượn, hạn trả → thuộc tính. Quầy, máy quét → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của bạn đọc và NV thư viện; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 9, "h4": 12.5, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
