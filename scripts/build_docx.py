from pathlib import Path
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "seyma_sonuc_ve_tartisma.md"
OUTDIR = ROOT / "outputs" / "seyma"
OUTDIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUTDIR / "SeymaNurAydin_Sonuc_ve_Tartisma_SIYAH_BASLIK.docx"

doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.8)
section.bottom_margin = Inches(0.8)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)

styles = doc.styles
styles["Normal"].font.name = "Times New Roman"
styles["Normal"].font.size = Pt(11)
styles["Normal"].paragraph_format.line_spacing = 1.15
styles["Normal"].paragraph_format.space_after = Pt(6)
for name, size, color in [("Title", 18, "000000"), ("Heading 1", 14, "000000"), ("Heading 2", 12, "000000")]:
    st = styles[name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string(color)
    st.paragraph_format.keep_with_next = True
for border in styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
    border.set(qn("w:val"), "nil")

def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)

def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char1, instr, fld_char2])

footer = section.footer.paragraphs[0]
add_page_number(footer)

lines = SOURCE.read_text(encoding="utf-8").splitlines()
i = 0
while i < len(lines):
    raw = lines[i].rstrip()
    if not raw:
        i += 1
        continue
    if raw.startswith("# "):
        p = doc.add_paragraph(style="Title")
        p.add_run(raw[2:].strip())
    elif raw.startswith("## "):
        doc.add_heading(raw[3:].strip(), level=1)
    elif raw.startswith("| "):
        table_lines = []
        while i < len(lines) and lines[i].startswith("|"):
            table_lines.append(lines[i])
            i += 1
        i -= 1
        parsed = [[c.strip() for c in row.strip("|").split("|")] for row in table_lines]
        parsed = [parsed[0]] + parsed[2:]
        table = doc.add_table(rows=len(parsed), cols=len(parsed[0]))
        table.style = "Table Grid"
        for r, row in enumerate(parsed):
            for c, value in enumerate(row):
                cell = table.cell(r, c)
                cell.text = value.replace("**", "")
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
                for p in cell.paragraphs:
                    p.paragraph_format.space_after = Pt(0)
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c >= 2 or r == 0 else WD_ALIGN_PARAGRAPH.LEFT
                    for run in p.runs:
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(8.5)
                        if r == 0:
                            run.font.bold = True
                            run.font.color.rgb = RGBColor(255, 255, 255)
                if r == 0:
                    set_cell_shading(cell, "000000")
                elif r % 2 == 0:
                    set_cell_shading(cell, "EAF0F8")
    elif raw.startswith("- "):
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(raw[2:].strip().replace("**", ""))
    elif raw[:3].rstrip(".").isdigit() and ". " in raw[:4]:
        p = doc.add_paragraph(style="List Number")
        p.add_run(raw.split(". ", 1)[1])
    elif raw.startswith("**Hazırlayan:**"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(raw.replace("**", "")).bold = True
    elif raw.startswith("**Ekip:**") or raw.startswith("**Proje:**"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(raw.replace("**", ""))
    else:
        p = doc.add_paragraph()
        text = raw.replace("**", "").replace("`", "")
        p.add_run(text)
    i += 1

doc.core_properties.title = "Ekip Karşılaştırması, En İyi Model Analizi ve Sonuç"
doc.core_properties.author = "Şeyma Nur Aydın"
doc.core_properties.subject = "FET445 Veri Madenciliği - Ekip Sigma"

# Word tema renklerinin başlıkları yeniden maviye çevirmesini önlemek için
# başlık paragraflarındaki her çalıştırmaya doğrudan siyah renk uygula ve
# varsa tema rengi niteliklerini kaldır.
for paragraph in doc.paragraphs:
    if paragraph.style and paragraph.style.name in {"Title", "Heading 1", "Heading 2"}:
        for run in paragraph.runs:
            run.font.color.rgb = RGBColor(0, 0, 0)
            color = run._r.get_or_add_rPr().find(qn("w:color"))
            if color is not None:
                color.set(qn("w:val"), "000000")
                color.attrib.pop(qn("w:themeColor"), None)
                color.attrib.pop(qn("w:themeTint"), None)
                color.attrib.pop(qn("w:themeShade"), None)
doc.save(OUTPUT)
print(OUTPUT)
