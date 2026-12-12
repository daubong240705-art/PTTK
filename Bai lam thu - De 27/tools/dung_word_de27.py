"""Dựng file Word bài làm thử Đề 27 (GaraMan). Chạy: python -X utf8 dung_word_de27.py <thư_mục_bài_làm>"""
from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(sys.argv[1])
IMG = ROOT / "hinh"
SRC = ROOT / "code" / "src" / "garaman"
OUT = ROOT / "BaiLam_De27_GaraMan.docx"

doc = Document()
sec = doc.sections[0]
sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = Cm(2.5)
sec.right_margin = Cm(2.0)
sec.top_margin = sec.bottom_margin = Cm(2.0)
TEXT_W_CM = 21.0 - 2.5 - 2.0

st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.font.size = Pt(13)
st.paragraph_format.space_after = Pt(4)
st.paragraph_format.line_spacing = 1.15

FIG = [0]


def set_font(run, name="Times New Roman", size=None, bold=None, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def para(text="", bold=False, italic=False, align=None, size=None, indent=True, after=None):
    p = doc.add_paragraph()
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align != "left":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent and align is None:
        p.paragraph_format.first_line_indent = Cm(1)
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    rich(p, text, bold=bold, italic=italic, size=size)
    return p


def rich(p, text, bold=False, italic=False, size=None):
    """**đậm** trong chuỗi."""
    parts = text.split("**")
    for i, t in enumerate(parts):
        if not t:
            continue
        r = p.add_run(t)
        set_font(r, size=size, bold=bold or i % 2 == 1, italic=italic)


def heading(text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_font(r, size=14 if level == 1 else 13, bold=True)
    if level == 1:
        r.font.color.rgb = RGBColor(0x8B, 0x00, 0x00)
    return p


def bullet(text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(2)
    rich(p, text)
    return p


def numbered(items):
    for i, t in enumerate(items, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        p.paragraph_format.space_after = Pt(2)
        rich(p, f"{i}. {t}")


def figure(file, caption, max_h_cm=22.0):
    path = IMG / file
    w, h = Image.open(path).size
    width_cm = min(TEXT_W_CM, max_h_cm * w / h)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    FIG[0] += 1
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(10)
    r = c.add_run(f"Hình {FIG[0]}. {caption}")
    set_font(r, size=12, italic=True, bold=False)


def fix_widths(t, widths_cm):
    """Ghi độ rộng cột vào tblGrid và từng ô (Word lẫn LibreOffice đều theo)."""
    t.autofit = False
    tbl = t._tbl
    tblPr = tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    grid = tbl.tblGrid
    for i, gc in enumerate(grid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(widths_cm[i] * 567)))
    for row in t.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Cm(widths_cm[i])


def shade(cell, color="E7E6E6"):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def table(rows, widths_cm, header=True, size=11.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths_cm[j])
            cell.text = ""
            lines = str(val).split("\n")
            for k, line in enumerate(lines):
                p = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.line_spacing = 1.05
                rich(p, line, bold=header and i == 0, size=size)
            if header and i == 0:
                shade(cell)
    fix_widths(t, widths_cm)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def scenario(rows):
    """Bảng kịch bản 2 cột: nhãn | nội dung."""
    t = doc.add_table(rows=len(rows), cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (k, v) in enumerate(rows):
        a, b = t.cell(i, 0), t.cell(i, 1)
        a.width, b.width = Cm(3.4), Cm(13.1)
        a.text = b.text = ""
        rich(a.paragraphs[0], k, bold=True, size=12)
        shade(a, "F2F2F2")
        lines = v if isinstance(v, list) else [v]
        for n, line in enumerate(lines):
            p = b.paragraphs[0] if n == 0 else b.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            rich(p, line, size=12)
    fix_widths(t, [3.4, 13.1])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def code(text, size=8.5):
    for line in text.rstrip("\n").split("\n"):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.left_indent = Cm(0.3)
        r = p.add_run(line if line else " ")
        set_font(r, name="Consolas", size=size)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ====================================================================== BÌA NGẮN
p = para("HỌC VIỆN CÔNG NGHỆ BƯU CHÍNH VIỄN THÔNG", bold=True, align="center", size=13, after=0)
para("KHOA CÔNG NGHỆ THÔNG TIN 1", bold=True, align="center", size=13)
para("BÀI KIỂM TRA (ÔN TẬP) – PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG THÔNG TIN (INT1342)", bold=True, align="center",
     size=14, after=2)
para("Đề số 27 – Hệ thống quản lý gara ô tô GaraMan", italic=True, align="center", size=13)
table([["Họ và tên:", "................................................", "Mã sinh viên:", "........................"],
       ["Lớp:", "................................................", "Ngày làm bài:", "........................"]],
      [3.0, 6.5, 3.2, 3.8], header=False, size=12)

para("**Phạm vi bài làm.** Hai chức năng được phân tích, thiết kế là (1) khách hàng **đặt lịch hẹn trực tuyến** và "
     "(2) nhân viên bán hàng **nhận xe vào sửa**. Thiết kế theo mô hình MVC như ví dụ trong bài giảng: lớp giao diện "
     "(*Frm), lớp điều khiển truy cập dữ liệu (*DAO, kế thừa lớp DAO giữ kết nối CSDL) và lớp thực thể. Tên lớp, thuộc "
     "tính dùng tiếng Anh để khớp với mã Java ở Câu 4b.")

# ====================================================================== CÂU 1
heading("Câu 1 (2 điểm)")
heading("a. Biểu đồ ca sử dụng", 2)
para("**Tác nhân.** Khách hàng (đặt lịch trực tuyến qua trang web, không cần đăng nhập) và Nhân viên bán hàng "
     "(đã đăng nhập). Nhân viên kỹ thuật không thao tác trên phần mềm nên không là tác nhân của hai chức năng này; "
     "họ chỉ là đối tượng được phân công.")
para("**Ca sử dụng.** Mỗi chức năng là một ca sử dụng chính, các bước con dùng lại được tách thành ca sử dụng "
     "«include»; thêm khách hàng mới chỉ xảy ra khi tìm không thấy nên là «extend» của Tìm khách hàng.")
figure("h1-usecase.png", "Biểu đồ ca sử dụng cho hai chức năng Đặt lịch hẹn trực tuyến và Nhận xe vào sửa", 14)
table([
    ["Ca sử dụng", "Mô tả"],
    ["Đặt lịch hẹn trực tuyến", "Khách hàng chọn ngày giờ còn trống, nhập thông tin cá nhân và xác nhận lịch hẹn."],
    ["Chọn ngày giờ hẹn", "Hiển thị các khung giờ còn trống của ngày khách chọn để khách chọn một giờ."],
    ["Nhập thông tin khách hàng", "Khách nhập họ tên, điện thoại, địa chỉ, email; khách cũ được nhận ra theo số điện thoại."],
    ["Nhận xe vào sửa", "NV bán hàng lập phiếu nhận xe: chọn khách, ghi xe, chọn dịch vụ/phụ tùng, phân công NV kỹ thuật."],
    ["Đăng nhập", "NV phải đăng nhập với vai trò bán hàng trước khi nhận xe."],
    ["Tìm khách hàng theo tên", "Tìm khách có tên chứa từ khóa để chọn."],
    ["Thêm khách hàng mới", "(extend) Khi không tìm thấy khách, NV nhập thông tin khách mới."],
    ["Tìm dịch vụ / phụ tùng theo tên", "Lặp lại cho mỗi dịch vụ, phụ tùng khách yêu cầu."],
    ["Chọn NV kỹ thuật phục vụ", "Phân công một NV kỹ thuật cho mỗi dịch vụ trong phiếu."],
], [5.2, 11.3])

heading("b. Kịch bản cho hai ca sử dụng", 2)
para("**Kịch bản 1 – Đặt lịch hẹn trực tuyến**", indent=False, align="left")
scenario([
    ("Ca sử dụng", "Đặt lịch hẹn trực tuyến"),
    ("Tác nhân", "Khách hàng"),
    ("Tiền điều kiện", "Khách hàng truy cập trang web GaraMan."),
    ("Hậu điều kiện", "Lịch hẹn được lưu với trạng thái \"đã đặt\"; khách mới được lưu vào danh sách khách hàng."),
    ("Kịch bản chính", [
        "1. Khách hàng Nguyễn Văn An vào trang chủ GaraMan, chọn menu **Đặt lịch hẹn**.",
        "2. Giao diện chọn ngày giờ hiện ra gồm: ô nhập ngày, nút **Xem giờ trống**, danh sách giờ, nút **Tiếp tục**.",
        "3. An nhập ngày 15/12/2026 và bấm **Xem giờ trống**.",
        "4. Hệ thống hiện các giờ còn trống của ngày 15/12/2026: 8:00, 9:00, 13:00, 15:00, 16:00 "
        "(10:00, 11:00, 14:00 đã có lịch).",
        "5. An chọn 9:00 và bấm **Tiếp tục**.",
        "6. Giao diện nhập thông tin hiện ra gồm: họ tên, điện thoại, địa chỉ, email, ghi chú, nút **Xác nhận**.",
        "7. An nhập: Nguyễn Văn An, 0912 345 678, 12 Trần Phú – Hà Đông, an.nv@example.com, ghi chú \"phanh trước "
        "kêu\", rồi bấm **Xác nhận**.",
        "8. Hệ thống lưu lịch hẹn, hiện thông báo \"Đặt lịch hẹn thành công: 9:00 ngày 15/12/2026\".",
        "9. An bấm **OK**, hệ thống quay về trang chủ.",
    ]),
    ("Ngoại lệ", [
        "4.1. Ngày đã kín lịch hoặc là ngày đã qua: hệ thống báo \"Ngày đã kín lịch, vui lòng chọn ngày khác\", "
        "quay lại bước 3.",
        "7.1. Thiếu họ tên hoặc số điện thoại: hệ thống báo nhập đủ thông tin, giữ nguyên giao diện.",
        "7.2. Số điện thoại 0912 345 678 đã có (khách cũ): hệ thống dùng lại khách hàng đó, không tạo khách mới.",
        "8.1. Giờ 9:00 vừa bị khách khác đặt: hệ thống báo \"Giờ hẹn vừa được đặt, vui lòng chọn giờ khác\", "
        "quay lại bước 2.",
    ]),
])
para("**Kịch bản 2 – Nhận xe vào sửa**", indent=False, align="left")
scenario([
    ("Ca sử dụng", "Nhận xe vào sửa"),
    ("Tác nhân", "Nhân viên bán hàng (tác nhân gián tiếp: khách hàng mang xe đến)"),
    ("Tiền điều kiện", "NV bán hàng Trần Thị Bình đã đăng nhập; khách mang xe đến quầy."),
    ("Hậu điều kiện", "Phiếu nhận xe được lưu cùng danh sách dịch vụ (có NV kỹ thuật phụ trách) và phụ tùng; "
                      "tồn kho phụ tùng giảm tương ứng."),
    ("Kịch bản chính", [
        "1. Khách Lê Văn Cường mang xe Toyota Vios biển 29A-123.45 đến gara. Bình chọn menu **Nhận xe** "
        "trên giao diện chính.",
        "2. Giao diện tìm khách hàng hiện ra gồm: ô nhập tên, nút **Tìm**, nút **Thêm mới**, bảng kết quả.",
        "3. Bình nhập \"Cường\" và bấm **Tìm**.",
        "4. Hệ thống hiện danh sách khách có tên chứa \"Cường\":",
        "    15 | Lê Văn Cường | 0987 654 321 | Cầu Giấy",
        "    27 | Phạm Quốc Cường | 0901 112 223 | Thanh Xuân",
        "5. Bình click dòng khách Lê Văn Cường – 0987 654 321.",
        "6. Giao diện nhận xe hiện ra gồm: tên khách, ô biển số, hãng xe, ô tìm dịch vụ/phụ tùng, nút **Tìm**, bảng "
        "kết quả, ô số lượng, nút **Thêm vào phiếu**, bảng đã chọn, nút **Chọn NV kỹ thuật**.",
        "7. Bình nhập biển số 29A-123.45, hãng Toyota. Khách yêu cầu thay dầu và má phanh. Bình nhập \"dầu\", "
        "bấm **Tìm**.",
        "8. Hệ thống hiện: Dịch vụ \"Thay dầu động cơ\" 150.000 đ; Phụ tùng \"Dầu Castrol 4 L\" 650.000 đ (tồn 20).",
        "9. Bình chọn \"Thay dầu động cơ\", số lượng 1, bấm **Thêm vào phiếu**; chọn \"Dầu Castrol 4 L\", số lượng 1, "
        "bấm **Thêm vào phiếu**. Bảng đã chọn có 2 dòng.",
        "10. Bình lặp lại bước 7–9 với từ khóa \"phanh\": thêm dịch vụ \"Thay má phanh\" 200.000 đ và phụ tùng "
        "\"Má phanh trước Vios\" 450.000 đ × 1.",
        "11. Bình bấm **Chọn NV kỹ thuật**.",
        "12. Giao diện chọn NV kỹ thuật hiện các dịch vụ đã chọn; mỗi dòng có hộp chọn NV kỹ thuật "
        "(Nguyễn Văn Dũng, Hoàng Văn Em, …).",
        "13. Bình chọn Dũng cho \"Thay dầu động cơ\", Em cho \"Thay má phanh\", bấm **Xác nhận**.",
        "14. Hệ thống lưu phiếu, trừ tồn kho và báo \"Nhận xe thành công! Mã phiếu: 1052\".",
        "15. Bình bấm **OK**, hệ thống quay về giao diện chính của NV bán hàng.",
    ]),
    ("Ngoại lệ", [
        "4.1. Không có khách tên \"Cường\" (khách mới): Bình bấm **Thêm mới**; giao diện thêm khách hiện ra; Bình nhập "
        "họ tên, điện thoại, địa chỉ, email và bấm **Lưu**; hệ thống lưu khách rồi chuyển sang giao diện nhận xe "
        "(bước 6).",
        "8.1. Không có dịch vụ/phụ tùng khớp từ khóa: bảng kết quả trống, Bình nhập từ khóa khác.",
        "9.1. Số lượng phụ tùng lớn hơn tồn kho: hệ thống báo \"Không đủ phụ tùng trong kho\".",
        "11.1. Chưa nhập biển số hoặc chưa chọn dịch vụ/phụ tùng nào: hệ thống báo và giữ nguyên giao diện.",
        "13.1. Một dịch vụ chưa được chọn NV kỹ thuật: hệ thống báo dòng còn thiếu.",
        "14.1. Lưu thất bại (mất kết nối, phụ tùng vừa hết): hệ thống hủy toàn bộ thao tác lưu, báo "
        "\"Lưu phiếu thất bại\".",
    ]),
])

# ====================================================================== CÂU 2
heading("Câu 2 (2 điểm)")
heading("a. Xác định các lớp thực thể", 2)
para("Dùng phương pháp **trích danh từ** từ mô tả hệ thống và hai kịch bản ở Câu 1b, sau đó xét từng danh từ là lớp "
     "thực thể hay chỉ là thuộc tính:")
bullet("Nhân viên quản lí, nhân viên bán hàng, nhân viên kho: cùng đăng nhập, chỉ khác vai trò → **một lớp User** "
       "với thuộc tính position.")
bullet("Khách hàng → **Customer**; xe (biển số, hãng) → **Car**; lịch hẹn → **Appointment**.")
bullet("Dịch vụ → **Service**; phụ tùng → **SparePart**; nhân viên kỹ thuật (không đăng nhập) → **Technician**.")
bullet("Một lần nhận xe với nhiều dịch vụ và phụ tùng → **RepairOrder** (phiếu sửa chữa). Quan hệ n-n giữa phiếu và "
       "dịch vụ/phụ tùng có thêm đơn giá, số lượng, NV kỹ thuật → tách thành lớp **UsedService**, **UsedSparePart**.")
bullet("Thanh toán của khách → **Bill**; nhà cung cấp → **Supplier**; lần nhập phụ tùng → **ImportBill**, mỗi dòng "
       "nhập → **ImportedSparePart**.")
bullet("Các danh từ ngày giờ, tên, số điện thoại, thông tin cá nhân, số lượng, đơn giá → **thuộc tính**. "
       "Hệ thống, gara, menu → không phải lớp thực thể. Các loại thống kê được tính từ dữ liệu trên, không lưu riêng.")
table([
    ["Lớp thực thể", "Ý nghĩa", "Thuộc tính cơ bản"],
    ["User", "Nhân viên dùng hệ thống", "username, password, fullName, position, phone"],
    ["Customer", "Khách hàng", "fullName, phone, address, email, note"],
    ["Car", "Xe của khách", "licensePlate, brand, model, note"],
    ["Appointment", "Lịch hẹn trực tuyến", "appointmentTime, createdTime, status, note"],
    ["Service", "Dịch vụ của gara", "name, price, description"],
    ["SparePart", "Phụ tùng trong kho", "name, unit, price, quantity, description"],
    ["Technician", "Nhân viên kỹ thuật", "fullName, phone, specialty"],
    ["RepairOrder", "Phiếu nhận xe / sửa chữa", "receiveDate, status, note"],
    ["UsedService", "Dịch vụ dùng trong phiếu", "price, quantity"],
    ["UsedSparePart", "Phụ tùng dùng trong phiếu", "price, quantity"],
    ["Bill", "Hóa đơn thanh toán", "paymentDate, totalAmount, paymentType, note"],
    ["Supplier", "Nhà cung cấp phụ tùng", "name, address, phone, email"],
    ["ImportBill", "Hóa đơn nhập phụ tùng", "importDate, totalAmount, note"],
    ["ImportedSparePart", "Một dòng phụ tùng nhập", "price, quantity"],
], [3.6, 5.0, 7.9])

heading("b. Biểu đồ lớp phân tích", 2)
para("Ở pha phân tích chỉ ghi tên thuộc tính (chưa có kiểu, chưa có id) và các quan hệ kèm bội số:")
figure("h2-lop-phan-tich.png", "Biểu đồ lớp thực thể pha phân tích", 21)
bullet("Một khách hàng có nhiều xe, nhiều lịch hẹn, nhiều phiếu sửa; mỗi phiếu thuộc một khách, một xe và do một "
       "NV bán hàng (User) lập.")
bullet("Một phiếu sửa có nhiều UsedService (mỗi dòng ứng với một Service và một Technician) và nhiều UsedSparePart "
       "(mỗi dòng ứng với một SparePart).")
bullet("Mỗi phiếu có tối đa một hóa đơn Bill; một User nhận nhiều hóa đơn.")
bullet("Một nhà cung cấp có nhiều hóa đơn nhập; mỗi hóa đơn nhập gồm nhiều ImportedSparePart, do một NV kho lập.")

# ====================================================================== CÂU 3
heading("Câu 3 (2 điểm)")
heading("a. Biểu đồ giao tiếp", 2)
para("Các đối tượng tham gia gồm lớp biên (*Frm), lớp điều khiển (*DAO) và lớp thực thể. Thông điệp được đánh số "
     "theo thứ tự thực hiện; điều kiện ghi trong ngoặc vuông; dấu * đánh dấu thông điệp lặp.")
figure("h3a-giao-tiep-dat-lich.png", "Biểu đồ giao tiếp ca sử dụng Đặt lịch hẹn trực tuyến", 15)
para("Ca sử dụng Nhận xe vào sửa có nhiều đối tượng nên được tách làm hai hình nối tiếp nhau; số thứ tự thông điệp "
     "ở hình sau tiếp nối hình trước.")
figure("h3b-giao-tiep-nhan-xe-1.png", "Biểu đồ giao tiếp ca sử dụng Nhận xe vào sửa – phần 1: chọn khách hàng", 15)
figure("h3c-giao-tiep-nhan-xe-2.png",
       "Biểu đồ giao tiếp ca sử dụng Nhận xe vào sửa – phần 2: chọn dịch vụ, phụ tùng, NV kỹ thuật", 17)

heading("b. Biểu đồ lớp thiết kế", 2)
para("**Thiết kế lớp thực thể** theo các bước trong bài giảng: bổ sung kiểu dữ liệu cho thuộc tính; bổ sung id cho "
     "các lớp; chuyển quan hệ liên kết thành quan hệ thành phần (ví dụ: Service là thành phần của UsedService, "
     "UsedService là thành phần của RepairOrder) và thêm thuộc tính tương ứng.")
figure("h5-lop-thuc-the-thiet-ke.png", "Biểu đồ lớp thực thể pha thiết kế", 22)
para("**Thiết kế lớp cho từng ca sử dụng** theo MVC: mỗi giao diện là một lớp *Frm (kế thừa JFrame, cài đặt "
     "ActionListener); mỗi nhóm truy cập dữ liệu là một lớp *DAO kế thừa DAO.")
figure("h6-thiet-ke-dat-lich.png", "Biểu đồ lớp thiết kế ca sử dụng Đặt lịch hẹn trực tuyến", 14)
figure("h7-thiet-ke-nhan-xe.png", "Biểu đồ lớp thiết kế ca sử dụng Nhận xe vào sửa", 22)
table([
    ["Tầng", "Lớp", "Vai trò"],
    ["Giao diện", "CustomerHomeFrm, BookAppointmentFrm, CustomerInfoFrm",
     "Trang chủ khách hàng; chọn ngày giờ còn trống; nhập thông tin và xác nhận lịch hẹn."],
    ["Giao diện", "SaleHomeFrm, SearchCustomerFrm, AddCustomerFrm, ReceiveCarFrm, SelectTechnicianFrm",
     "Giao diện chính NV bán hàng; tìm khách; thêm khách; chọn dịch vụ/phụ tùng; phân công NV kỹ thuật."],
    ["Điều khiển", "DAO và AppointmentDAO, CustomerDAO, ServiceDAO, SparePartDAO, TechnicianDAO, RepairOrderDAO",
     "DAO giữ kết nối CSDL; mỗi lớp con đọc/ghi bảng tương ứng."],
    ["Thực thể", "User, Customer, Car, Appointment, Service, SparePart, Technician, RepairOrder, UsedService, "
                 "UsedSparePart", "Chứa dữ liệu trao đổi giữa giao diện và DAO."],
], [2.6, 6.6, 7.3])

# ====================================================================== CÂU 4
heading("Câu 4 (2 điểm)")
heading("a. Thiết kế các bảng dữ liệu", 2)
para("Áp dụng các bước trong bài giảng: (B1) mỗi lớp thực thể thành một bảng; (B2) thuộc tính kiểu cơ bản thành "
     "cột; (B3) quan hệ thành phần/liên kết giữa hai lớp thành quan hệ 1-n giữa hai bảng; (B4) định nghĩa khóa chính "
     "id và khóa ngoại ở bảng phía \"nhiều\"; (B5) quan hệ n-n (RepairOrder–Service, RepairOrder–SparePart, "
     "ImportBill–SparePart) đã được tách thành bảng trung gian tblUsedService, tblUsedSparePart, "
     "tblImportedSparePart; quan hệ 1-1 RepairOrder–Bill giữ hai bảng, khóa ngoại repairOrderId của tblBill đặt UNIQUE.")
figure("h8-csdl.png", "Thiết kế cơ sở dữ liệu GaraMan", 22)
table([
    ["Bảng", "Khóa ngoại", "Tham chiếu tới"],
    ["tblCar", "customerId", "tblCustomer"],
    ["tblAppointment", "customerId", "tblCustomer"],
    ["tblRepairOrder", "customerId, carId, userId", "tblCustomer, tblCar, tblUser"],
    ["tblUsedService", "repairOrderId, serviceId, technicianId", "tblRepairOrder, tblService, tblTechnician"],
    ["tblUsedSparePart", "repairOrderId, sparePartId", "tblRepairOrder, tblSparePart"],
    ["tblBill", "repairOrderId (UNIQUE), userId", "tblRepairOrder, tblUser"],
    ["tblImportBill", "supplierId, userId", "tblSupplier, tblUser"],
    ["tblImportedSparePart", "importBillId, sparePartId", "tblImportBill, tblSparePart"],
], [4.2, 6.0, 6.3])
para("Câu lệnh tạo bảng (MySQL) cho các bảng dùng trực tiếp trong hai ca sử dụng; các bảng còn lại có trong tệp "
     "code/garaman.sql:", indent=False)
sql = (ROOT / "code" / "garaman.sql").read_text(encoding="utf-8")
keep = []
for block in sql.split("\n\n"):
    if any(t in block for t in ("tblCustomer (", "tblAppointment (", "tblCar (", "tblRepairOrder (",
                                "tblUsedService (", "tblUsedSparePart (")):
        keep.append(block.strip())
code("\n\n".join(keep), size=8.5)

heading("b. Mã Java sinh từ các lớp ở Câu 3", 2)
para("Mã được tổ chức thành ba gói đúng như biểu đồ gói ở Câu 5a: **garaman.model** (thực thể), **garaman.dao** "
     "(điều khiển) và **garaman.view** (giao diện Swing). Toàn bộ mã đã biên dịch thành công bằng JDK 21 "
     "(javac), mở được bằng NetBeans/IntelliJ.")
para("**Phạm vi thuộc tính/biến:**", indent=False)
bullet("Thuộc tính của lớp thực thể và lớp giao diện để **private** (đóng gói), truy cập qua getter/setter hoặc "
       "qua sự kiện của chính giao diện.")
bullet("Thuộc tính con của DAO để **protected static**: các lớp DAO con dùng trực tiếp, cả chương trình dùng chung "
       "một kết nối.")
bullet("Hằng khung giờ SLOTS trong BookAppointmentFrm là **private static final**; biến cục bộ (danh sách kết quả, "
       "PreparedStatement) chỉ sống trong phương thức.")
bullet("Hàm khởi tạo, actionPerformed() và các phương thức nghiệp vụ của DAO để **public**; hàm phụ read(), "
       "insertCar(), startOfDay() để **private**.")
para("**Giải thích các phương thức chính:**", indent=False)
table([
    ["Lớp", "Phương thức", "Giải thích"],
    ["DAO", "DAO()", "Nạp driver MySQL, mở kết nối dùng chung nếu chưa có."],
    ["AppointmentDAO", "getBookedTime(date)", "Lấy các giờ đã có lịch trong ngày, bỏ lịch đã hủy."],
    ["AppointmentDAO", "addAppointment(a)", "Thêm lịch hẹn, gán id sinh tự động; trả về true/false."],
    ["CustomerDAO", "searchCustomer(name)", "Tìm khách có tên chứa từ khóa (LIKE)."],
    ["CustomerDAO", "getCustomerByPhone(phone)", "Tìm khách theo số điện thoại; null nếu chưa có."],
    ["CustomerDAO", "addCustomer(c)", "Thêm khách mới, gán id cho đối tượng."],
    ["ServiceDAO / SparePartDAO", "searchService(key) / searchSparePart(key)", "Tìm dịch vụ / phụ tùng theo tên."],
    ["TechnicianDAO", "getAllTechnician()", "Lấy danh sách NV kỹ thuật để phân công."],
    ["RepairOrderDAO", "addRepairOrder(o)", "Trong một giao dịch: thêm xe nếu mới, thêm phiếu, các dòng dịch vụ, "
                                            "phụ tùng, trừ tồn kho; lỗi thì rollback."],
    ["Các lớp *Frm", "Hàm khởi tạo", "Tạo và bố trí các thành phần giao diện, nhận dữ liệu từ giao diện trước "
                                     "(User, Customer, danh sách đã chọn)."],
    ["Các lớp *Frm", "actionPerformed(e)", "Xử lý nút bấm theo đúng thứ tự thông điệp ở Hình 3–5, gọi DAO, "
                                           "mở giao diện kế tiếp hoặc báo kết quả."],
], [3.8, 4.8, 7.9], size=11)

order = ["model/User.java", "model/Customer.java", "model/Car.java", "model/Appointment.java", "model/Service.java",
         "model/SparePart.java", "model/Technician.java", "model/UsedService.java", "model/UsedSparePart.java",
         "model/RepairOrder.java", "dao/DAO.java", "dao/AppointmentDAO.java", "dao/CustomerDAO.java",
         "dao/ServiceDAO.java", "dao/SparePartDAO.java", "dao/TechnicianDAO.java", "dao/RepairOrderDAO.java",
         "view/customer/CustomerHomeFrm.java", "view/customer/BookAppointmentFrm.java",
         "view/customer/CustomerInfoFrm.java", "view/sale/SaleHomeFrm.java", "view/sale/SearchCustomerFrm.java",
         "view/sale/AddCustomerFrm.java", "view/sale/ReceiveCarFrm.java", "view/sale/SelectTechnicianFrm.java"]
groups = [("Gói garaman.model", "model/"), ("Gói garaman.dao", "dao/"), ("Gói garaman.view", "view/")]
for title, prefix in groups:
    para(f"**{title}**", indent=False, align="left")
    for f in order:
        if f.startswith(prefix):
            p = para(f"// {f.split('/')[-1]}", italic=True, indent=False, align="left", size=11, after=0)
            code((SRC / f).read_text(encoding="utf-8"))

# ====================================================================== CÂU 5
heading("Câu 5 (2 điểm)")
heading("a. Biểu đồ gói", 2)
figure("h9-goi.png", "Biểu đồ gói của hệ thống GaraMan (các lớp ở Câu 3)", 14)
bullet("**garaman.view** «boundary» gồm hai gói con: view.customer (giao diện khách hàng) và view.sale "
       "(giao diện NV bán hàng); phụ thuộc javax.swing.")
bullet("**garaman.dao** «control» gồm DAO và các lớp DAO con; phụ thuộc java.sql (JDBC).")
bullet("**garaman.model** «entity» gồm các lớp thực thể; không phụ thuộc gói nào khác.")
bullet("Chiều phụ thuộc một chiều view → dao → model (và view → model), nên thay đổi giao diện không ảnh hưởng "
       "tầng dữ liệu.")

heading("b. Biểu đồ triển khai – kiến trúc ba tầng J2EE", 2)
figure("h10-trien-khai.png", "Biểu đồ triển khai GaraMan theo kiến trúc ba tầng J2EE", 15)
bullet("**Tầng trình diễn (client):** PC của khách hàng và của nhân viên chỉ cần trình duyệt web, giao tiếp với máy "
       "chủ ứng dụng qua HTTP/HTTPS.")
bullet("**Tầng nghiệp vụ:** máy chủ ứng dụng Java EE (GlassFish/WildFly). Web Container chạy JSP/Servlet ứng với các "
       "giao diện *Frm và servlet điều hướng; EJB Container chạy Session Bean/DAO và các thực thể. Ứng dụng được "
       "đóng gói thành garaman.ear.")
bullet("**Tầng dữ liệu:** máy chủ CSDL MySQL chứa garaman_db với các bảng ở Câu 4a; tầng nghiệp vụ truy cập qua "
       "JDBC trên TCP/IP.")

doc.save(OUT)
print(OUT, "figures:", FIG[0])
