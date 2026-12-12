"""Dựng file Word bài làm rút gọn (Câu 1, 2, 3, 5) từ một spec. Dùng: from wordlib import write_exam."""
from __future__ import annotations

import json
import os
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

IMG = Path(".")
doc = None
TEXT_W_CM = 21.0 - 2.5 - 2.0
FIG = [0]


def _new():
    global doc
    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.0)
    sec.top_margin = sec.bottom_margin = Cm(2.0)
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.font.size = Pt(13)
    st.paragraph_format.space_after = Pt(4)
    st.paragraph_format.line_spacing = 1.15
    FIG[0] = 0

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




def write_exam(root, s):
    """s: dict gồm de, system, title, intro, uc_para, scen1, scen2, ent_bullets, comm_note, design_para,
    f1, f2 (tên ngắn 2 chức năng), deploy_para, sizes (tuỳ chọn: cao tối đa từng hình, cm)."""
    global IMG
    root = Path(root)
    IMG = root / "hinh"
    _new()
    sz = {"h1": 13, "h2": 20, "h3": 12, "h4": 19, "h5": 14, "h6": 20, "h7": 9.5, "h8": 10}
    sz.update(s.get("sizes", {}))
    sz.update(json.loads(os.environ.get("PTTK_SIZES", "{}")))  # thử cỡ hình từ ngoài
    para("BÀI KIỂM TRA – PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG THÔNG TIN (INT1342)", bold=True, align="center", size=14,
         after=2)
    para(f"Đề số {s['de']} – {s['title']}", italic=True, align="center", size=13)
    table([["Họ và tên:", "................................................", "Mã sinh viên:", "........................"],
           ["Lớp:", "................................................", "Ngày làm bài:", "........................"]],
          [3.0, 6.5, 3.2, 3.8], header=False, size=12)
    para(s["intro"])

    heading("Câu 1")
    heading("a. Biểu đồ ca sử dụng", 2)
    para(s["uc_para"])
    figure("h1-usecase.png", "Biểu đồ ca sử dụng", sz["h1"])
    heading("b. Kịch bản", 2)
    for sc in (s["scen1"], s["scen2"]):
        para(f"**Kịch bản – {sc['name']}**", indent=False, align="left")
        scenario(sc["rows"])

    heading("Câu 2")
    heading("a. Các lớp thực thể", 2)
    para("Trích danh từ từ mô tả và kịch bản:")
    for b in s["ent_bullets"]:
        bullet(b)
    heading("b. Biểu đồ lớp phân tích", 2)
    figure("h2-lop-phan-tich.png", "Biểu đồ lớp thực thể pha phân tích", sz["h2"])

    heading("Câu 3")
    heading("a. Biểu đồ giao tiếp", 2)
    para(s.get("comm_note", "Thông điệp đánh số theo thứ tự; [ ] là điều kiện; * là lặp."))
    figure("h3-giao-tiep-1.png", f"Biểu đồ giao tiếp – {s['f1']}", sz["h3"])
    figure("h4-giao-tiep-2.png", f"Biểu đồ giao tiếp – {s['f2']}", sz["h4"])
    heading("b. Biểu đồ lớp thiết kế", 2)
    para(s.get("design_para", "Thêm kiểu dữ liệu và id cho lớp thực thể; liên kết chuyển thành kết tập (thoi rỗng ở "
                               "lớp chứa); mỗi giao diện là một lớp *Frm, mỗi nhóm truy cập dữ liệu là một lớp *DAO "
                               "kế thừa DAO."))
    figure("h5-thiet-ke-1.png", f"Biểu đồ lớp thiết kế – {s['f1']}", sz["h5"])
    figure("h6-thiet-ke-2.png", f"Biểu đồ lớp thiết kế – {s['f2']}", sz["h6"])

    heading("Câu 5")
    heading("a. Biểu đồ gói", 2)
    figure("h7-goi.png", "Biểu đồ gói", sz["h7"])
    heading("b. Biểu đồ triển khai (3 tầng, J2EE)", 2)
    para(s["deploy_para"])
    figure("h8-trien-khai.png", "Biểu đồ triển khai ba tầng J2EE", sz["h8"])
    out = root / f"BaiLam_De{s['de']}_{s['system']}_RutGon.docx"
    doc.save(out)
    return out


def to_pdf(docx_path):
    """Xuất PDF bằng LibreOffice, trả về số trang."""
    import subprocess
    import fitz
    docx_path = Path(docx_path)
    subprocess.run([r"C:\Program Files\LibreOffice\program\soffice.exe", "--headless", "--convert-to", "pdf",
                    "--outdir", str(docx_path.parent), str(docx_path)], capture_output=True)
    pdf = docx_path.with_suffix(".pdf")
    return pdf, len(fitz.open(pdf))
