"""Dựng PA04_Nhom04_TaiLieuKiemThu.docx từ bản nguồn markdown, theo bố cục Template#3-KiemThu-Compact.

Cách chạy (từ thư mục gốc repo):
    python PA/PA04/nguon_soan/build_docx.py
Sau đó mở tệp .docx trong Word, bấm chuột phải vào mục lục > Update Field (hoặc chạy bước xuất PDF bằng Word).
"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "PA04_Nhom04_TaiLieuKiemThu.md"
OUT = HERE.parent / "PA04_Nhom04_TaiLieuKiemThu.docx"

BLUE = "0070C0"
BAND = "4F81BD"
FONT = "Cambria"
CODE_FONT = "Consolas"
PAGE_W = Cm(21.0)
MARGIN = Cm(2.0)
TEXT_W_CM = 17.0


# ---------- tiện ích XML ----------
def shade(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_width(cell, cm):
    tc_pr = cell._tc.get_or_add_tcPr()
    w = OxmlElement("w:tcW")
    w.set(qn("w:w"), str(int(cm * 567)))
    w.set(qn("w:type"), "dxa")
    tc_pr.append(w)


def set_table_borders(table, color="808080", size=4):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(size))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def repeat_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def no_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    tr_pr.append(el)


def bottom_border(paragraph, color=BLUE, size=6):
    p_pr = paragraph._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single")
    b.set(qn("w:sz"), str(size))
    b.set(qn("w:space"), "1")
    b.set(qn("w:color"), color)
    bdr.append(b)
    p_pr.append(bdr)


def top_border(paragraph, color=BLUE, size=6):
    p_pr = paragraph._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:top")
    b.set(qn("w:val"), "single")
    b.set(qn("w:sz"), str(size))
    b.set(qn("w:space"), "1")
    b.set(qn("w:color"), color)
    bdr.append(b)
    p_pr.append(bdr)


def add_field(paragraph, instr, placeholder=""):
    """Chèn trường Word (PAGE, TOC...)."""
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    run._r.append(begin)
    run2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instr
    run2._r.append(it)
    run3 = paragraph.add_run()
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    run3._r.append(sep)
    paragraph.add_run(placeholder)
    run4 = paragraph.add_run()
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run4._r.append(end)
    return paragraph


def set_font(run, name=FONT, size=None, bold=None, italic=None, color=None):
    run.font.name = name
    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        r_fonts.set(qn(attr), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)


# ---------- định dạng chữ trong dòng ----------
TOKEN = re.compile(r"(\*\*.+?\*\*|`[^`]+`|(?<![\w*])\*[^*\s][^*]*?\*(?![\w*]))")


def add_inline(paragraph, text, size=None, base_bold=False, base_italic=False, color=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        bold, italic, font = base_bold, base_italic, FONT
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            inner = part[2:-2]
            # cho phép *nghiêng* lồng trong **đậm**
            for sub in TOKEN.split(inner):
                if not sub:
                    continue
                it = base_italic
                if sub.startswith("*") and sub.endswith("*") and len(sub) > 2:
                    sub, it = sub[1:-1], True
                f = CODE_FONT if sub.startswith("`") and sub.endswith("`") else FONT
                if f == CODE_FONT:
                    sub = sub[1:-1]
                r = paragraph.add_run(sub)
                set_font(r, f, size, True, it, color)
            continue
        if part.startswith("`") and part.endswith("`") and len(part) > 2:
            part, font = part[1:-1], CODE_FONT
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            part, italic = part[1:-1], True
        r = paragraph.add_run(part)
        set_font(r, font, size if font == FONT else (size - 0.5 if size else 9.5), bold, italic, color)


def para_fmt(p, before=0, after=4, line=1.1, align=None):
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if align is not None:
        p.alignment = align


# ---------- bảng ----------
def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def plain_len(s):
    s = re.sub(r"<br>", " ", s)
    s = re.sub(r"[*`]", "", s)
    return len(s)


def column_widths(rows, ncol):
    if ncol == 2:
        return [3.4, TEXT_W_CM - 3.4]
    # Mỗi cột có độ rộng tối thiểu đủ chứa từ dài nhất (và tiêu đề cột ngắn trên một dòng),
    # phần còn lại chia theo độ dài trung bình nội dung (lấy mũ 0,7 để cột dài không lấn hết).
    CHAR_CM = 0.2
    mins, weights = [], []
    for c in range(ncol):
        cells = [r[c] if c < len(r) else "" for r in rows]
        words = [w for t in cells for w in re.sub(r"[*`]|<br>", " ", t).split()]
        longest = max((len(w) for w in words), default=3)
        head = plain_len(rows[0][c]) if plain_len(rows[0][c]) <= 14 else 0
        mins.append(min(max(longest, head) * CHAR_CM + 0.35, 5.0))
        avg = sum(plain_len(t) for t in cells[1:]) / max(len(cells) - 1, 1)
        weights.append(max(avg, 1) ** 0.7)
    spare = TEXT_W_CM - sum(mins)
    if spare <= 0:
        return [TEXT_W_CM * m / sum(mins) for m in mins]
    return [m + spare * w / sum(weights) for m, w in zip(mins, weights)]


def add_table(doc, lines):
    rows = [split_row(l) for l in lines]
    header, body = rows[0], rows[2:]
    ncol = len(header)
    body = [r + [""] * (ncol - len(r)) for r in body]
    is_spec = ncol == 2 and header[0].lower().startswith("test case")
    size = 9 if ncol >= 5 else 9.5
    table = doc.add_table(rows=1 + len(body), cols=ncol)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    widths = column_widths([header] + body, ncol)

    def fill(cell, text, bold=False, italic=False, color=None):
        cell.paragraphs[0].text = ""
        chunks = text.split("<br>")
        for i, chunk in enumerate(chunks):
            p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
            para_fmt(p, 1, 1, 1.05)
            add_inline(p, chunk.strip(), size, bold, italic, color)

    for c in range(ncol):
        cell = table.rows[0].cells[c]
        shade(cell, BLUE)
        fill(cell, header[c], bold=True, italic=is_spec, color="FFFFFF")
    repeat_header(table.rows[0])
    for r, row in enumerate(body, start=1):
        for c in range(ncol):
            cell = table.rows[r].cells[c]
            italic_label = is_spec and c == 0
            fill(cell, row[c], italic=italic_label)
        if is_spec:
            no_split(table.rows[r]) if plain_len(" ".join(row)) < 400 else None
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(int(sum(widths) * 567)))
    tbl_w.set(qn("w:type"), "dxa")
    for c, gc in enumerate(table._tbl.tblGrid.findall(qn("w:gridCol"))):
        gc.set(qn("w:w"), str(int(widths[c] * 567)))
    for row in table.rows:
        for c, cell in enumerate(row.cells):
            set_cell_width(cell, widths[c])
    # giữ dòng tiêu đề bảng đi cùng dòng đầu tiên, tránh tiêu đề nằm lẻ cuối trang
    for cell in table.rows[0].cells:
        for par in cell.paragraphs:
            par.paragraph_format.keep_with_next = True
    sp = doc.add_paragraph()
    para_fmt(sp, 0, 2)
    return table


# ---------- trang bìa, header, footer ----------
def cover(doc, meta_lines):
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    para_fmt(p, 0, 18, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("NHẬP MÔN CÔNG NGHỆ PHẦN MỀM")
    set_font(r, FONT, 20, True)

    band = doc.add_table(rows=1, cols=1)
    band.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = band.rows[0].cells[0]
    shade(cell, BAND)
    set_cell_width(cell, TEXT_W_CM)
    cell.paragraphs[0].text = ""
    for k, (text, sz) in enumerate((("", 14), ("TÀI LIỆU KIỂM THỬ", 40), ("HỆ THỐNG VERICITE", 18), ("", 14))):
        pp = cell.paragraphs[0] if k == 0 else cell.add_paragraph()
        para_fmt(pp, 2, 2, align=WD_ALIGN_PARAGRAPH.CENTER)
        if text:
            rr = pp.add_run(text)
            set_font(rr, FONT, sz, True, color="FFFFFF")

    doc.add_paragraph()
    p = doc.add_paragraph()
    para_fmt(p, 12, 4)
    p.paragraph_format.left_indent = Cm(8.5)
    add_inline(p, "*Tài liệu kiểm thử cho đồ án VeriCite, gồm kế hoạch kiểm thử và các test case, theo biểu mẫu Template#3-KiemThu-Compact.*", 12)
    for line in (
        "Nhóm 04 · Lớp 24_3",
        "Lê Tấn Phát (24120115) · Lâm Duy Minh (24120091)",
        "Tạ Quang Mạnh (24120089) · Vương Hữu Khang (24120070)",
    ):
        p = doc.add_paragraph()
        para_fmt(p, 0, 2)
        p.paragraph_format.left_indent = Cm(8.5)
        add_inline(p, line, 11)
    for _ in range(6):
        doc.add_paragraph()
    for line in ("Bộ môn Công nghệ phần mềm", "Khoa Công nghệ thông tin", "Đại học Khoa học tự nhiên TP HCM"):
        p = doc.add_paragraph()
        para_fmt(p, 0, 2, align=WD_ALIGN_PARAGRAPH.CENTER)
        add_inline(p, line, 12)


def header_footer(section):
    section.different_first_page_header_footer = True
    hp = section.header.paragraphs[0]
    hp.text = ""
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W_CM), WD_TAB_ALIGNMENT.RIGHT)
    r = hp.add_run("Nhập môn công nghệ phần mềm")
    set_font(r, FONT, 10, True, color=BLUE)
    r = hp.add_run("\tTài liệu kiểm thử")
    set_font(r, FONT, 10, True)
    bottom_border(hp)

    fp = section.footer.paragraphs[0]
    fp.text = ""
    fp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W_CM), WD_TAB_ALIGNMENT.RIGHT)
    top_border(fp)
    r = fp.add_run("ĐH Khoa học Tự nhiên TPHCM | Bộ môn Công nghệ phần mềm\t")
    set_font(r, FONT, 9.5)
    add_field(fp, "PAGE", "1")
    for run in fp.runs[1:]:
        set_font(run, FONT, 9.5, True, color=BLUE)


def setup_styles(doc):
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    for name, size, color in (("Heading 1", 22, BLUE), ("Heading 2", 15, "000000"), ("Heading 3", 12, "000000")):
        h = doc.styles[name]
        h.font.name = FONT
        h.font.size = Pt(size)
        h.font.bold = True
        h.font.italic = name == "Heading 3"
        h.font.color.rgb = RGBColor.from_string(color)
        r_fonts = h.element.rPr.find(qn("w:rFonts"))
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            r_fonts.set(qn(attr), FONT)
        for t in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if r_fonts.get(qn(t)) is not None:
                del r_fonts.attrib[qn(t)]
        h.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10)
        h.paragraph_format.space_after = Pt(6)
        h.paragraph_format.keep_with_next = True


# ---------- chuyển markdown ----------
def build():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = PAGE_W, Cm(29.7)
    sec.left_margin = sec.right_margin = MARGIN
    sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.0)
    setup_styles(doc)
    header_footer(sec)

    cover(doc, [])
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    p = doc.add_paragraph()
    para_fmt(p, 0, 12, align=WD_ALIGN_PARAGRAPH.CENTER)
    r = p.add_run("MỤC LỤC")
    set_font(r, FONT, 26, True, color=BLUE)
    add_field(doc.add_paragraph(), 'TOC \\o "1-3" \\h \\z \\u', "Bấm chuột phải > Update Field để cập nhật mục lục.")

    i = 0
    skip_toc = False
    first_h1 = True
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("# "):  # tiêu đề tài liệu: đã có ở trang bìa
            i += 1
            continue
        if s.startswith("## "):
            title = s[3:]
            if title == "Mục lục":
                skip_toc = True
                i += 1
                continue
            skip_toc = False
            if title.startswith("1 ") and first_h1:
                # trang giới thiệu như mẫu, đặt trước Mục 1
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
                p = doc.add_paragraph()
                para_fmt(p, 24, 24, align=WD_ALIGN_PARAGRAPH.CENTER)
                r = p.add_run("TÀI LIỆU KIỂM THỬ")
                set_font(r, FONT, 34, True, color=BLUE)
                intro = [
                    "Tài liệu kiểm thử hệ thống VeriCite (nhóm 04) gồm:",
                ]
                for t in intro:
                    pp = doc.add_paragraph()
                    add_inline(pp, t, 11)
                for t in (
                    "Bảng đánh giá thành viên và phân công (Mục 1).",
                    "Danh sách 41 test case và đặc tả chi tiết 10 test case quan trọng nhất (Mục 2).",
                    "Kế hoạch kiểm thử: mục tiêu, phạm vi, chiến lược, môi trường, dữ liệu, tiêu chí, mức lỗi, lịch, rủi ro, sản phẩm bàn giao (Mục 3).",
                    "Ma trận phủ yêu cầu, câu hỏi và giả định đã chốt, nhật ký tra cứu dữ liệu mẫu (Phụ lục A, B, C).",
                ):
                    pp = doc.add_paragraph(style="List Bullet")
                    add_inline(pp, t, 11)
                for t in meta:
                    pp = doc.add_paragraph()
                    para_fmt(pp, 6, 2)
                    add_inline(pp, t, 10)
                first_h1 = False
            doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            h = doc.add_heading(level=1)
            add_inline(h, title, 22, True, False, BLUE)
            i += 1
            continue
        if skip_toc:
            i += 1
            continue
        if s.startswith("### "):
            h = doc.add_heading(level=2)
            add_inline(h, s[4:], 15, True)
            i += 1
            continue
        if s.startswith("#### "):
            if s[5:].startswith("2.2.") and "Test case" in s:
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            h = doc.add_heading(level=3)
            add_inline(h, s[5:], 12, True, True)
            i += 1
            continue
        if s.startswith("**Môn học:**") or s.startswith("**Tài liệu căn cứ:**"):
            i += 1
            continue
        if s == "---" or s == "":
            i += 1
            continue
        if s.startswith("|"):
            block = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                block.append(lines[i])
                i += 1
            add_table(doc, block)
            continue
        m_bullet = re.match(r"^(\s*)- (.*)$", line)
        m_num = re.match(r"^(\s*)(\d+)\. (.*)$", line)
        if m_bullet:
            p = doc.add_paragraph(style="List Bullet")
            para_fmt(p, 0, 3)
            add_inline(p, m_bullet.group(2), 11)
            i += 1
            continue
        if m_num:
            p = doc.add_paragraph()
            para_fmt(p, 0, 3)
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            add_inline(p, f"{m_num.group(2)}. {m_num.group(3)}", 11)
            i += 1
            continue
        p = doc.add_paragraph()
        caption = re.match(r"^\*\*Bảng [A-Z0-9.]+\*\*", s)
        para_fmt(p, 6 if caption else 0, 4, align=WD_ALIGN_PARAGRAPH.CENTER if caption else WD_ALIGN_PARAGRAPH.JUSTIFY)
        add_inline(p, s, 10.5 if caption else 11)
        if caption:
            p.paragraph_format.keep_with_next = True
        i += 1

    doc.save(OUT)
    print(f"Đã ghi {OUT}")


# Dòng thông tin ở đầu bản nguồn (Môn học, Tài liệu căn cứ) đưa vào trang giới thiệu.
meta = []
for _l in SRC.read_text(encoding="utf-8").splitlines():
    if _l.startswith("**Môn học:**") or _l.startswith("**Tài liệu căn cứ:**"):
        meta.append(_l)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    build()
