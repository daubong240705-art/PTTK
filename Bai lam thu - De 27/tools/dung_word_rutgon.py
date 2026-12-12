"""Dựng file Word bản rút gọn (60 phút, bỏ Câu 4) Đề 27. Chạy: python -X utf8 dung_word_de27.py <thư_mục_bài_làm>"""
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
OUT = ROOT / "BaiLam_De27_GaraMan_RutGon.docx"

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


# ====================================================================== ĐẦU BÀI
para("BÀI KIỂM TRA – PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG THÔNG TIN (INT1342)", bold=True, align="center", size=14, after=2)
para("Đề số 27 – Hệ thống quản lý gara ô tô GaraMan", italic=True, align="center", size=13)
table([["Họ và tên:", "................................................", "Mã sinh viên:", "........................"],
       ["Lớp:", "................................................", "Ngày làm bài:", "........................"]],
      [3.0, 6.5, 3.2, 3.8], header=False, size=12)
para("Hai chức năng: (1) khách hàng **đặt lịch hẹn trực tuyến**; (2) NV bán hàng **nhận xe vào sửa**. "
     "Thiết kế theo MVC: lớp giao diện *Frm, lớp truy cập dữ liệu *DAO (kế thừa DAO), lớp thực thể.")

# ====================================================================== CÂU 1
heading("Câu 1")
heading("a. Biểu đồ ca sử dụng", 2)
para("Tác nhân: Khách hàng, NV bán hàng. «include»: các bước con bắt buộc; «extend»: Thêm khách hàng mới chỉ xảy ra "
     "khi tìm không thấy khách.")
figure("h1-usecase.png", "Biểu đồ ca sử dụng", 13)

heading("b. Kịch bản", 2)
para("**Kịch bản 1 – Đặt lịch hẹn trực tuyến**", indent=False, align="left")
scenario([
    ("Tác nhân", "Khách hàng"),
    ("Tiền điều kiện", "Khách hàng vào trang web GaraMan."),
    ("Hậu điều kiện", "Lịch hẹn được lưu."),
    ("Kịch bản chính", [
        "1. Khách An chọn menu **Đặt lịch hẹn**.",
        "2. Giao diện chọn ngày giờ hiện ra: ô ngày, danh sách giờ, nút **Tiếp tục**.",
        "3. An chọn ngày 15/12/2026.",
        "4. Hệ thống hiện các giờ còn trống: 8:00, 9:00, 13:00, 15:00.",
        "5. An chọn 9:00, bấm **Tiếp tục**.",
        "6. Giao diện nhập thông tin hiện ra: họ tên, điện thoại, email, nút **Xác nhận**.",
        "7. An nhập Nguyễn Văn An, 0912 345 678, an@gmail.com, bấm **Xác nhận**.",
        "8. Hệ thống lưu lịch hẹn, báo \"Đặt lịch thành công 9:00 ngày 15/12/2026\".",
    ]),
    ("Ngoại lệ", [
        "4.1. Ngày đã kín lịch: hệ thống báo, An chọn ngày khác.",
        "7.1. Số điện thoại đã có (khách cũ): hệ thống dùng lại khách đó, không thêm mới.",
    ]),
])
para("**Kịch bản 2 – Nhận xe vào sửa**", indent=False, align="left")
scenario([
    ("Tác nhân", "NV bán hàng"),
    ("Tiền điều kiện", "NV bán hàng Bình đã đăng nhập; khách mang xe đến."),
    ("Hậu điều kiện", "Phiếu nhận xe được lưu (dịch vụ, phụ tùng, NV kỹ thuật)."),
    ("Kịch bản chính", [
        "1. Bình chọn menu **Nhận xe**.",
        "2. Giao diện tìm khách hiện ra: ô tên, nút **Tìm**, nút **Thêm mới**, bảng kết quả.",
        "3. Bình nhập \"Cường\", bấm **Tìm**.",
        "4. Hệ thống hiện: 15 | Lê Văn Cường | 0987 654 321; 27 | Phạm Quốc Cường | 0901 112 223.",
        "5. Bình chọn Lê Văn Cường.",
        "6. Giao diện nhận xe hiện ra: ô biển số, ô tìm DV/PT, nút **Tìm**, bảng kết quả, bảng đã chọn, "
        "nút **Chọn NV KT**.",
        "7. Bình nhập biển số 29A-123.45, nhập \"dầu\", bấm **Tìm**.",
        "8. Hệ thống hiện: DV Thay dầu 150.000 đ; PT Dầu Castrol 4 L 650.000 đ.",
        "9. Bình chọn cả hai, số lượng 1. Lặp lại bước 7–9 với \"phanh\": chọn DV Thay má phanh, PT Má phanh trước.",
        "10. Bình bấm **Chọn NV KT**; giao diện hiện các dịch vụ đã chọn, mỗi dòng có hộp chọn NV kỹ thuật.",
        "11. Bình chọn Dũng cho Thay dầu, Em cho Thay má phanh, bấm **Xác nhận**.",
        "12. Hệ thống lưu phiếu, báo \"Nhận xe thành công\".",
    ]),
    ("Ngoại lệ", [
        "4.1. Không có khách tên \"Cường\": Bình bấm **Thêm mới**, nhập thông tin khách, hệ thống lưu khách rồi "
        "chuyển sang bước 6.",
        "8.1. Không tìm thấy DV/PT: Bình nhập từ khóa khác.",
    ]),
])

# ====================================================================== CÂU 2
heading("Câu 2")
heading("a. Các lớp thực thể", 2)
para("Trích danh từ từ mô tả và kịch bản:")
bullet("Khách hàng → **Customer**; lịch hẹn → **Appointment**; NV bán hàng → **User**; NV kỹ thuật → **Technician**.")
bullet("Dịch vụ → **Service**; phụ tùng → **SparePart**; lần nhận xe → **RepairOrder** (phiếu sửa chữa).")
bullet("Phiếu có nhiều dịch vụ, phụ tùng kèm giá, số lượng (quan hệ n-n) → tách lớp **UsedService**, "
       "**UsedSparePart**.")
bullet("Ngày giờ, tên, điện thoại, biển số, số lượng, đơn giá → thuộc tính. Hệ thống, menu → không phải lớp.")

heading("b. Biểu đồ lớp phân tích", 2)
figure("h2-lop-phan-tich.png", "Biểu đồ lớp thực thể pha phân tích", 20)

# ====================================================================== CÂU 3
heading("Câu 3")
heading("a. Biểu đồ giao tiếp", 2)
para("Thông điệp đánh số theo thứ tự; [ ] là điều kiện; * là lặp.")
figure("h3-giao-tiep-dat-lich.png", "Biểu đồ giao tiếp – Đặt lịch hẹn trực tuyến", 12)
figure("h4-giao-tiep-nhan-xe.png", "Biểu đồ giao tiếp – Nhận xe vào sửa", 19)

heading("b. Biểu đồ lớp thiết kế", 2)
para("Thêm kiểu dữ liệu và id cho lớp thực thể; liên kết chuyển thành kết tập (thoi rỗng ở lớp chứa); "
     "mỗi giao diện là một lớp *Frm, mỗi nhóm truy cập dữ liệu là một lớp *DAO.")
figure("h5-thiet-ke-dat-lich.png", "Biểu đồ lớp thiết kế – Đặt lịch hẹn trực tuyến", 14)
figure("h6-thiet-ke-nhan-xe.png", "Biểu đồ lớp thiết kế – Nhận xe vào sửa", 20)

# ====================================================================== CÂU 5
heading("Câu 5")
heading("a. Biểu đồ gói", 2)
figure("h7-goi.png", "Biểu đồ gói", 9.5)
heading("b. Biểu đồ triển khai (3 tầng, J2EE)", 2)
para("Tầng trình diễn: trình duyệt của khách và NV; tầng nghiệp vụ: máy chủ ứng dụng Java EE (Web container chứa "
     "các trang giao diện, EJB container chứa DAO và thực thể); tầng dữ liệu: máy chủ MySQL, kết nối qua JDBC.")
figure("h8-trien-khai.png", "Biểu đồ triển khai ba tầng J2EE", 10)


doc.save(OUT)
print(OUT)
