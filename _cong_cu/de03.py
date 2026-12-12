"""Đề 3 – LibMan: bạn đọc tìm thông tin tài liệu; NV thư viện nhập tài liệu từ nhà cung cấp.

Tìm tài liệu giống Đề 1 nên dùng lại hình 3, 5 và kịch bản 1 của Đề 1.
"""
import sys
from pathlib import Path

from pttk_lib import AP, class_grid, comm, deploy, design_uc, package_diagram, usecase_diagram
from thongke import copy_figs, scen1_of
from wordlib import to_pdf, write_exam

ROOT = Path(sys.argv[1])
H = ROOT / "hinh"
H.mkdir(parents=True, exist_ok=True)
copy_figs(ROOT, "Bai lam thu - De 01", ["h3-giao-tiep-1.png", "h5-thiet-ke-1.png"])

# ---------------------------------------------------------------- 1a
usecase_diagram(
    H / "h1-usecase.png", "LibMan",
    actors=[("bd", "Bạn đọc", 150), ("nv", "NV thư viện", 640)],
    mains=[("tim", "Tìm thông tin\ntài liệu", "bd", 200), ("nhap", "Nhập tài liệu từ\nnhà cung cấp", "nv", 700)],
    subs=[("ct", "Xem chi tiết tài liệu", "tim", 200), ("dn", "Đăng nhập", "nhap", 470),
          ("ncc", "Tìm nhà cung cấp\ntheo tên", "nhap", 640),
          ("tl", "Quét mã tài liệu,\nnhập SL + đơn giá", "nhap", 810),
          ("hd", "In hóa đơn,\nthanh toán cho NCC", "nhap", 980)],
    extends=[("tncc", "Thêm nhà\ncung cấp mới", "ncc"), ("ttl", "Thêm tài\nliệu mới", "tl")],
)

# ---------------------------------------------------------------- 2b
class_grid(
    H / "h2-lop-phan-tich.png",
    [("reader", 1, 0, "Reader", ["-fullName", "-birthday", "-address", "-phone"]),
     ("ib", 0, 1, "ImportBill", ["-importDate", "-totalAmount", "-paymentStatus"]),
     ("sup", 0, 2, "Supplier", ["-name", "-address", "-phone", "-email"]),
     ("user", 0, 0, "User", ["-username", "-password", "-fullName", "-position"]),
     ("idc", 1, 1, "ImportedDocument", ["-quantity", "-price"]),
     ("doc", 1, 2, "Document", ["-code", "-title", "-author", "-publisher", "-year", "-quantity"])],
    [("user", "ib", "1", "*"), ("sup", "ib", "1", "*"), ("ib", "idc", "1", "*"), ("doc", "idc", "1", "*")],
)

# ---------------------------------------------------------------- 3a (UC2)
comm(H / "h4-giao-tiep-2.png", "Nhập tài liệu từ nhà cung cấp", "NV thư viện",
     forms=[("home", ":LibrarianHomeFrm", 120), ("ss", ":SearchSupplierFrm", 500), ("im", ":ImportFrm", 940),
            ("bill", ":ImportBillFrm", 1320)],
     daos=[("sd", ":SupplierDAO", 500), ("dd", ":DocumentDAO", 940), ("bd", ":ImportBillDAO", 1320)],
     amsgs={"home": [("1: chọn menu Nhập tài liệu", True)],
            "ss": [("3: nhập tên NCC, click Tìm", True), ("5: [chưa có] nhập thông tin NCC,\nclick Thêm mới", True),
                   ("7: chọn NCC", True)],
            "im": [("9*: quét mã (hoặc nhập mã), click Tìm", True),
                   ("11*: [chưa có] nhập tài liệu mới,\nclick Thêm", True),
                   ("13*: nhập SL, đơn giá, click Thêm", True), ("14: click Submit", True)],
            "bill": [("16: click Thanh toán và In", True), ("18: báo thành công, in hóa đơn", False)]},
     fmsgs=[("home", "ss", [("2: SearchSupplierFrm(u)", True)]), ("ss", "im", [("8: ImportFrm(u, s)", True)]),
            ("im", "bill", [("15: ImportBillFrm(u, b)", True)])],
     dmsgs=[("ss", "sd", [("4: searchSupplier(name)", True), ("6: [chưa có] addSupplier(s)", True)]),
            ("im", "dd", [("10*: getDocumentByCode(code)", True), ("12*: [chưa có] addDocument(d)", True)]),
            ("bill", "bd", [("17: addImportBill(b)", True)])],
     note="Dấu *: thông điệp lặp cho mỗi tài liệu nhập.")

# ---------------------------------------------------------------- 3b (UC2)
design_uc(H / "h6-thiet-ke-2.png",
          forms=[("home", "LibrarianHomeFrm", ["-user: User", "-btnImport: JButton"],
                  ["+LibrarianHomeFrm(u: User)", AP]),
                 ("ss", "SearchSupplierFrm", ["-txtName: JTextField", "-tblSupplier: JTable", "-btnAddNew: JButton"],
                  ["+SearchSupplierFrm(u: User)", AP]),
                 ("im", "ImportFrm", ["-supplier: Supplier", "-txtCode: JTextField", "-txtQuantity: JTextField",
                                      "-txtPrice: JTextField", "-tblImported: JTable", "-bill: ImportBill"],
                  ["+ImportFrm(u: User, s: Supplier)", AP]),
                 ("bill", "ImportBillFrm", ["-bill: ImportBill", "-tblDetail: JTable", "-btnPay: JButton"],
                  ["+ImportBillFrm(u: User,", "    b: ImportBill)", AP])],
          daos=[("sd", "SupplierDAO", ["+searchSupplier(name: String):", "    Supplier[]",
                                       "+addSupplier(s: Supplier): boolean"], "ss"),
                ("dd", "DocumentDAO", ["+getDocumentByCode(code: String):", "    Document",
                                       "+addDocument(d: Document): boolean"], "im"),
                ("bd", "ImportBillDAO", ["+addImportBill(b: ImportBill):", "    boolean"], "bill")],
          ents=[("ib", "ImportBill", ["-id: int", "-importDate: Date", "-totalAmount: float", "-supplier: Supplier",
                                      "-user: User", "-list: ImportedDocument[]"]),
                ("idc", "ImportedDocument", ["-id: int", "-document: Document", "-quantity: int", "-price: float"]),
                ("doc", "Document", ["-id: int", "-code: String", "-title: String", "-author: String",
                                     "-quantity: int"]),
                ("sup", "Supplier", ["-id: int", "-name: String", "-address: String", "-phone: String"])],
          ent_rels=[("ib", "idc"), ("idc", "doc"), ("ib", "sup")],
          note="Các lớp *Frm kế thừa JFrame, cài đặt ActionListener; thoi rỗng ở lớp chứa; tam giác rỗng: kế thừa.")

# ---------------------------------------------------------------- 5
package_diagram(H / "h7-goi.png", "libman",
                ["ReaderHomeFrm", "SearchDocumentFrm", "DocumentDetailFrm", "LibrarianHomeFrm", "SearchSupplierFrm",
                 "ImportFrm", "ImportBillFrm"],
                ["DAO", "DocumentDAO", "SupplierDAO", "ImportBillDAO"],
                ["User", "Reader", "Document", "Supplier", "ImportBill", "ImportedDocument"])
deploy(H / "h8-trien-khai.png", "libman", ["PC bạn đọc", "PC nhân viên thư viện"], "libman_db (tbl...)")

# ---------------------------------------------------------------- Word
spec = dict(
    de=3, system="LibMan", title="Hệ thống quản lý thư viện LibMan",
    f1="Tìm thông tin tài liệu", f2="Nhập tài liệu từ nhà cung cấp",
    intro="Hai chức năng: (1) bạn đọc **tìm thông tin tài liệu**; (2) NV thư viện **nhập tài liệu từ nhà cung cấp**. "
          "Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.",
    uc_para="Tác nhân: Bạn đọc, NV thư viện. «include»: các bước con bắt buộc; «extend»: thêm nhà cung cấp / tài liệu "
            "mới chỉ xảy ra khi tìm không thấy.",
    scen1=scen1_of("de01.py"),
    scen2=dict(name="Nhập tài liệu từ nhà cung cấp", rows=[
        ("Tác nhân", "NV thư viện"),
        ("Tiền điều kiện", "NV thư viện Lan đã đăng nhập."),
        ("Hậu điều kiện", "Hóa đơn nhập được lưu, in và thanh toán; số lượng tài liệu tăng."),
        ("Kịch bản chính", [
            "1. Lan chọn menu **Nhập tài liệu**.",
            "2. Giao diện tìm NCC hiện ra: ô tên, nút **Tìm**, nút **Thêm mới**, bảng kết quả.",
            "3. Lan nhập \"Giáo dục\", bấm **Tìm**; hệ thống hiện: 2 | NXB Giáo dục Việt Nam | 024 3822 0801; 7 | "
            "Công ty Sách Giáo dục Hà Nội | 024 3512 6688.",
            "4. Lan chọn NXB Giáo dục Việt Nam.",
            "5. Giao diện nhập tài liệu hiện ra: ô mã tài liệu, nút **Tìm**, **Thêm mới**, ô số lượng, ô đơn giá, "
            "bảng đã nhập, nút **Submit**.",
            "6. Lan quét mã GT0123; hệ thống hiện Giải tích 1 – Nguyễn Đình Trí (còn 12 cuốn).",
            "7. Lan nhập SL 50, đơn giá 75.000 đ, bấm **Thêm**. Lặp bước 6–7 với mã GT0207: Vật lý đại cương 1, SL "
            "40, đơn giá 85.000 đ.",
            "8. Lan bấm **Submit**; hóa đơn nhập hiện ra: NCC, 2 dòng, tổng 7.150.000 đ.",
            "9. Lan bấm **Thanh toán và In**; hệ thống lưu, báo thành công và in hóa đơn nhập để thanh toán cho NCC.",
        ]),
        ("Ngoại lệ", [
            "3.1. Chưa có NCC: Lan bấm **Thêm mới**, nhập tên, địa chỉ, điện thoại; hệ thống lưu rồi sang bước 5.",
            "6.1. Mã chưa có: Lan bấm **Thêm mới**, nhập mã, tên, tác giả, NXB, năm; hệ thống lưu rồi hiện tài liệu "
            "vừa thêm.",
        ]),
    ]),
    ent_bullets=[
        "Bạn đọc → **Reader**; NV thư viện → **User**; nhà cung cấp → **Supplier**; tài liệu → **Document**.",
        "Hóa đơn nhập → **ImportBill**; mỗi dòng tài liệu nhập kèm số lượng, đơn giá (quan hệ n-n giữa hóa đơn nhập "
        "và tài liệu) → **ImportedDocument**.",
        "Mã tài liệu, tên, tác giả, số lượng, đơn giá, ngày nhập, trạng thái thanh toán → thuộc tính. Menu, mã vạch → "
        "không phải lớp.",
    ],
    deploy_para="Tầng trình diễn: trình duyệt của bạn đọc và NV thư viện; tầng nghiệp vụ: máy chủ ứng dụng Java EE "
                "(Web container chứa các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ "
                "MySQL, kết nối qua JDBC.",
    sizes={"h3": 9, "h4": 15, "h5": 8, "h6": 16},
)
out = write_exam(ROOT, spec)
print(out, to_pdf(out))
