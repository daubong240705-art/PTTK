"""Đề 2 – LibMan: bạn đọc đăng kí làm thẻ bạn đọc; NV thư viện nhận trả tài liệu."""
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
    mains=[("dk", "Đăng kí làm\nthẻ bạn đọc", "bd", 200), ("tra", "Nhận trả tài liệu", "nv", 700)],
    subs=[("dn", "Đăng nhập", "tra", 470), ("tim", "Tìm bạn đọc\ntheo mã thẻ", "tra", 640),
          ("chon", "Chọn tài liệu trả", "tra", 810), ("in", "In phiếu trả", "tra", 980)],
    extends=[("phat", "Nhập tiền phạt\n(hỏng, trả muộn)", "chon")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("reader", 0, 0, "Reader", ["-fullName", "-birthday", "-address", "-phone", "-email"]),
     ("bs", 0, 1, "BorrowSlip", ["-borrowDate", "-note"]),
     ("user", 0, 2, "User", ["-username", "-password", "-fullName", "-position"]),
     ("card", 1, 0, "Card", ["-cardCode", "-cardType", "-issueDate", "-expiryDate"]),
     ("bd", 1, 1, "BorrowedDocument", ["-dueDate", "-returnDate", "-fine", "-note"]),
     ("rs", 1, 2, "ReturnSlip", ["-returnDate", "-totalFine", "-note"]),
     ("doc", 2, 1, "Document", ["-code", "-title", "-author", "-publisher", "-year", "-quantity"])],
    [("reader", "bs", "1", "*"), ("user", "bs", "1", "*"), ("reader", "card", "1", "1"),
     ("bs", "bd", "1", "*"), ("user", "rs", "1", "*"), ("rs", "bd", "0..1", "*"), ("bd", "doc", "*", "1")],
)

# ---------------------------------------------------------------- 3a
comm(H / "h3-giao-tiep-1.png", "Đăng kí làm thẻ bạn đọc", "Bạn đọc",
     forms=[("home", ":ReaderHomeFrm", 140), ("reg", ":RegisterCardFrm", 560)],
     daos=[("rd", ":ReaderDAO", 560)],
     amsgs={"home": [("1: chọn menu Đăng kí thẻ", True)],
            "reg": [("3: nhập thông tin bạn đọc và thẻ,\nclick Thêm", True), ("5: thông báo thành công", False)]},
     fmsgs=[("home", "reg", [("2: RegisterCardFrm()", True)])],
     dmsgs=[("reg", "rd", [("4: addReader(r)", True)])])

comm(H / "h4-giao-tiep-2.png", "Nhận trả tài liệu", "NV thư viện",
     forms=[("home", ":LibrarianHomeFrm", 120), ("sr", ":SearchReaderFrm", 480), ("ret", ":ReturnFrm", 880),
            ("slip", ":ReturnSlipFrm", 1260)],
     daos=[("rd", ":ReaderDAO", 480), ("bdd", ":BorrowedDocumentDAO", 880), ("rsd", ":ReturnSlipDAO", 1260)],
     amsgs={"home": [("1: chọn menu Nhận trả tài liệu", True)],
            "sr": [("3: quét thẻ (hoặc nhập mã thẻ),\nclick Tìm", True)],
            "ret": [("7*: chọn tài liệu trả; [hỏng, muộn]\nnhập tiền phạt", True), ("8: click Tạo phiếu trả", True)],
            "slip": [("10: click Xác nhận", True), ("12: in phiếu trả, thu tiền phạt", False)]},
     fmsgs=[("home", "sr", [("2: SearchReaderFrm(u)", True)]), ("sr", "ret", [("5: ReturnFrm(u, r)", True)]),
            ("ret", "slip", [("9: ReturnSlipFrm(u, rs)", True)])],
     dmsgs=[("sr", "rd", [("4: getReaderByCard(code)", True)]),
            ("ret", "bdd", [("6: getBorrowingDocument(r)", True)]),
            ("slip", "rsd", [("11: addReturnSlip(rs)", True)])],
     note="Dấu *: lặp cho mỗi tài liệu bạn đọc đem trả.")

# ---------------------------------------------------------------- 3b
design_uc(H / "h5-thiet-ke-1.png",
          forms=[("home", "ReaderHomeFrm", ["-btnRegister: JButton"], ["+ReaderHomeFrm()", AP]),
                 ("reg", "RegisterCardFrm", ["-txtFullName: JTextField", "-txtBirthday: JTextField",
                                             "-txtAddress: JTextField", "-txtPhone: JTextField",
                                             "-txtEmail: JTextField", "-cbxCardType: JComboBox",
                                             "-btnAdd: JButton"], ["+RegisterCardFrm()", AP])],
          daos=[("rd", "ReaderDAO", ["+addReader(r: Reader): boolean"], "reg")],
          ents=[("reader", "Reader", ["-id: int", "-fullName: String", "-birthday: Date", "-address: String",
                                      "-phone: String", "-email: String", "-card: Card"]),
                ("card", "Card", ["-id: int", "-cardCode: String", "-cardType: String", "-issueDate: Date",
                                  "-expiryDate: Date"])],
          ent_rels=[("reader", "card")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "LibrarianHomeFrm", ["-user: User", "-btnReturn: JButton"],
                  ["+LibrarianHomeFrm(u: User)", AP]),
                 ("sr", "SearchReaderFrm", ["-txtCardCode: JTextField", "-btnSearch: JButton"],
                  ["+SearchReaderFrm(u: User)", AP]),
                 ("ret", "ReturnFrm", ["-reader: Reader", "-list: BorrowedDocument[]", "-tblBorrowing: JTable",
                                       "-txtFine: JTextField", "-btnCreate: JButton"],
                  ["+ReturnFrm(u: User, r: Reader)", AP]),
                 ("slip", "ReturnSlipFrm", ["-slip: ReturnSlip", "-tblDetail: JTable", "-btnConfirm: JButton"],
                  ["+ReturnSlipFrm(u: User,", "    rs: ReturnSlip)", AP])],
          daos=[("rd", "ReaderDAO", ["+getReaderByCard(code: String):", "    Reader"], "sr"),
                ("bdd", "BorrowedDocumentDAO", ["+getBorrowingDocument(r: Reader):", "    BorrowedDocument[]"], "ret"),
                ("rsd", "ReturnSlipDAO", ["+addReturnSlip(rs: ReturnSlip):", "    boolean"], "slip")],
          ents=[("rs", "ReturnSlip", ["-id: int", "-returnDate: Date", "-totalFine: float", "-user: User",
                                      "-list: BorrowedDocument[]"]),
                ("bd", "BorrowedDocument", ["-id: int", "-document: Document", "-dueDate: Date",
                                            "-returnDate: Date", "-fine: float", "-note: String"]),
                ("doc", "Document", ["-id: int", "-code: String", "-title: String", "-author: String"]),
                ("user", "User", ["-id: int", "-fullName: String", "-position: String"]),
                ("reader", "Reader", ["-id: int", "-fullName: String", "-phone: String", "-card: Card"])],
          ent_rels=[("rs", "bd"), ("bd", "doc"), ("rs", "user")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "libman",
                ["ReaderHomeFrm", "RegisterCardFrm", "LibrarianHomeFrm", "SearchReaderFrm", "ReturnFrm",
                 "ReturnSlipFrm"],
                ["DAO", "ReaderDAO", "BorrowedDocumentDAO", "ReturnSlipDAO"],
                ["User", "Reader", "Card", "Document", "BorrowSlip", "BorrowedDocument", "ReturnSlip"])
deploy(H / "h8-trien-khai.png", "libman", ["PC bạn đọc", "PC nhân viên thư viện"], "libman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=2, system="LibMan", title="Hệ thống quản lý thư viện LibMan",
    f1="Đăng kí làm thẻ bạn đọc", f2="Nhận trả tài liệu",
    intro="Hai chức năng: (1) bạn đọc **đăng kí làm thẻ bạn đọc** trực tuyến; (2) NV thư viện **nhận trả tài liệu** "
          "từ bạn đọc. Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Bạn đọc, NV thư viện. «include»: các bước con bắt buộc; «extend»: nhập tiền phạt chỉ xảy ra "
            "khi tài liệu hỏng hoặc trả muộn.",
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
    scen2=dict(name="Nhận trả tài liệu", rows=[
        ("Tác nhân", "NV thư viện"),
        ("Tiền điều kiện", "NV Minh đã đăng nhập; bạn đọc đem tài liệu đến trả."),
        ("Hậu điều kiện", "Phiếu trả được lưu; tài liệu được đánh dấu đã trả, tiền phạt (nếu có) được ghi nhận."),
        ("Kịch bản chính", [
            "1. Minh chọn menu **Nhận trả tài liệu**.",
            "2. Giao diện tìm bạn đọc hiện ra: ô mã thẻ, nút **Tìm**.",
            "3. Minh quét thẻ của Lan (mã BD2026-0158).",
            "4. Hệ thống hiện danh sách tài liệu Lan đang mượn: Giáo trình CSDL (hạn 10/12/2026); Lập trình Java "
            "(hạn 20/12/2026); Tạp chí Tin học số 5 (hạn 20/12/2026).",
            "5. Minh tích chọn Giáo trình CSDL và Lập trình Java. Giáo trình CSDL trả muộn 2 ngày, Minh nhập phạt "
            "10.000 đ.",
            "6. Minh bấm **Tạo phiếu trả**; phiếu trả hiện ra: 2 tài liệu, ngày trả 12/12/2026, tổng phạt 10.000 đ.",
            "7. Minh bấm **Xác nhận**; hệ thống lưu, in phiếu trả; Minh thu 10.000 đ và giao phiếu cho Lan.",
        ]),
        ("Ngoại lệ", [
            "4.1. Mã thẻ không tồn tại hoặc hết hạn: hệ thống báo, Minh nhập lại mã.",
            "5.1. Tài liệu bị hỏng: Minh nhập thêm tiền phạt hỏng và ghi chú tình trạng.",
        ]),
    ]),
    ent_bullets=[
        "Bạn đọc → **Reader**; thẻ bạn đọc → **Card** (mỗi bạn đọc một thẻ); NV thư viện → **User**; tài liệu → "
        "**Document**.",
        "Lần mượn → **BorrowSlip**; mỗi tài liệu trong một lần mượn có hạn trả, ngày trả, tiền phạt → "
        "**BorrowedDocument**.",
        "Phiếu trả → **ReturnSlip**, gồm nhiều BorrowedDocument được trả cùng lúc.",
        "Họ tên, mã thẻ, ngày mượn, ngày trả, tiền phạt → thuộc tính. Hệ thống, menu → không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của bạn đọc và NV thư viện; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 9, "h4": 12.5, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
