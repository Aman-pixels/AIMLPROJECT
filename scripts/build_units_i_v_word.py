"""Build an editable, all-text Word version of the completed Units I–V worksheets."""
from html.parser import HTMLParser
from pathlib import Path
import runpy

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.platypus import SimpleDocTemplate, Paragraph, PageBreak, Spacer, KeepTogether

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/docx/AL58_Research_Methodology_Units_I-V_Completed.docx'
SCRIPTS = [
    ROOT / 'scripts/fill_methodology_worksheet.py',
    ROOT / 'scripts/fill_unit2_worksheet.py',
    ROOT / 'scripts/fill_units3_5_worksheet.py',
]

class RichText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.bold = False
        self.italic = False
        self.href = None

    def handle_starttag(self, tag, attrs):
        if tag in ('b', 'strong'):
            self.bold = True
        elif tag in ('i', 'em'):
            self.italic = True
        elif tag == 'link':
            self.href = dict(attrs).get('href')
        elif tag == 'br':
            self.parts.append(('\n', self.bold, self.italic, self.href))

    def handle_endtag(self, tag):
        if tag in ('b', 'strong'):
            self.bold = False
        elif tag in ('i', 'em'):
            self.italic = False
        elif tag == 'link':
            self.href = None

    def handle_data(self, data):
        if data:
            self.parts.append((data, self.bold, self.italic, self.href))

def add_hyperlink(paragraph, text, url, bold=False, italic=False):
    rid = paragraph.part.relate_to(
        url,
        'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink',
        is_external=True,
    )
    hyperlink = OxmlElement('w:hyperlink')
    hyperlink.set(qn('r:id'), rid)
    run = OxmlElement('w:r')
    props = OxmlElement('w:rPr')
    rfonts = OxmlElement('w:rFonts')
    rfonts.set(qn('w:ascii'), 'Times New Roman')
    rfonts.set(qn('w:hAnsi'), 'Times New Roman')
    props.append(rfonts)
    col = OxmlElement('w:color')
    col.set(qn('w:val'), '000000')
    props.append(col)
    if bold:
        props.append(OxmlElement('w:b'))
    if italic:
        props.append(OxmlElement('w:i'))
    run.append(props)
    txt = OxmlElement('w:t')
    txt.text = text
    run.append(txt)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)

def add_rich_text(paragraph, text):
    parser = RichText()
    parser.feed(text)
    for value, bold, italic, href in parser.parts:
        if value == '\n':
            paragraph.add_run().add_break()
        elif href:
            add_hyperlink(paragraph, value, href, bold=bold, italic=italic)
        else:
            run = paragraph.add_run(value)
            run.bold = bold
            run.italic = italic
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10.5)
            run.font.color.rgb = None  # inherit the black document style

def story_from(script_path):
    # Preserve the source scripts' written content without regenerating PDFs.
    SimpleDocTemplate.build = lambda *args, **kwargs: None
    data = runpy.run_path(str(script_path))
    return data['story']

def flatten(elements):
    for element in elements:
        if isinstance(element, KeepTogether):
            yield from flatten(element._content)
        else:
            yield element

def set_font(style, size, bold=False, italic=False):
    style.font.name = 'Times New Roman'
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = italic
    style.font.color.rgb = RGBColor(0, 0, 0)
    style._element.rPr.rFonts.set(qn('w:ascii'), 'Times New Roman')
    style._element.rPr.rFonts.set(qn('w:hAnsi'), 'Times New Roman')

def add_cover(doc):
    lines = [
        ('RAMAIAH INSTITUTE OF TECHNOLOGY', 15, True, 5),
        ('BANGALORE - 560054', 13, True, 2),
        ('(Autonomous Institute, Affiliated to VTU)', 10.5, False, 14),
        ('Department of Computer Science & Engineering', 13, True, 13),
        ('10-Mark Component', 13, True, 23),
        ('FLOODSCOPE', 18, True, 5),
        ('Machine Learning-Based Flood Risk Prediction', 14, True, 3),
        ('Using Environmental and Hydrological Data', 14, True, 8),
        ('AL58: Research Methodology and Intellectual Property Rights', 12, True, 23),
        ('Submitted By', 14, True, 6),
    ]
    for text, size, bold, after in lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(after)
        run = p.add_run(text)
        run.bold = bold
        run.font.name = 'Times New Roman'
        run.font.size = Pt(size)
        run.font.color.rgb = None

    table = doc.add_table(rows=2, cols=2)
    table.style = 'Table Grid'
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.columns[0].width = Inches(2.15)
    table.columns[1].width = Inches(2.15)
    for row in table.rows:
        for cell in row.cells:
            cell.width = Inches(2.15)
            cell.vertical_alignment = 1
    for idx, label in enumerate(['Name', 'USN']):
        p = table.cell(0, idx).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(label)
        r.bold = True
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)
    for idx, value in enumerate(['Aman Kundal', '1MS24CS016']):
        p = table.cell(1, idx).paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(value)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(11)

    for text, size, bold, after in [
        ('Submitted to', 14, True, 3),
        ('Swetha M', 14, True, 9),
        ('Ramaiah Institute of Technology', 14, True, 2),
        ('(Autonomous Institute, Affiliated to VTU)', 10.5, False, 2),
        ('MSR Nagar, MSRIT Post, Bangalore-560054', 10.5, False, 7),
        ('Aug-Dec 2026', 13, True, 0),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.bold = bold
        r.font.name = 'Times New Roman'
        r.font.size = Pt(size)
    doc.add_page_break()

def main():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(.72)
    sec.bottom_margin = Inches(.68)
    sec.left_margin = Inches(.78)
    sec.right_margin = Inches(.78)

    styles = doc.styles
    set_font(styles['Normal'], 10.5)
    styles['Normal'].paragraph_format.space_after = Pt(4)
    styles['Normal'].paragraph_format.line_spacing = 1.08
    set_font(styles['Title'], 19, bold=True)
    set_font(styles['Heading 1'], 14, bold=True)
    set_font(styles['Heading 2'], 11.5, bold=True)
    set_font(styles['Heading 3'], 10.5, bold=True)
    for name in ['Title', 'Heading 1', 'Heading 2', 'Heading 3']:
        styles[name].paragraph_format.keep_with_next = True
        styles[name].paragraph_format.space_before = Pt(9 if name != 'Title' else 0)
        styles[name].paragraph_format.space_after = Pt(5)

    add_cover(doc)

    for script_index, script in enumerate(SCRIPTS):
        if script_index:
            doc.add_page_break()
        elements = list(flatten(story_from(script)))
        for element in elements:
            if isinstance(element, PageBreak):
                # Let Word paginate the reflowed text naturally instead of
                # preserving page breaks from the smaller-font PDF layout.
                continue
            if isinstance(element, Spacer) or not isinstance(element, Paragraph):
                continue

            raw = element.text
            plain_probe = raw.replace('<b>', '').replace('</b>', '').strip()
            style_name = element.style.name

            # The cover and running header are already recreated as editable text.
            if plain_probe == 'AL58 · Research Methodology and Intellectual Property Rights':
                continue
            if plain_probe == 'UNIT I · RESEARCH PROPOSAL & LITERATURE SCOPING WORKSHEET · COMPLETED':
                raw = 'UNIT I · RESEARCH PROPOSAL AND LITERATURE SCOPING'
                style_name = 'Unit'
            elif plain_probe == 'UNIT II · RESEARCH DESIGN CASE STUDY WORKSHEET · COMPLETED':
                raw = 'UNIT II · RESEARCH DESIGN'
                style_name = 'Unit'
            elif plain_probe == 'UNITS III, IV & V · WORKSHEETS · COMPLETED':
                continue
            if plain_probe.startswith('AL58 · UNIT I · LITERATURE SCOPING AND ATTRIBUTION'):
                raw = 'UNIT I · LITERATURE SCOPING AND ATTRIBUTION'
                style_name = 'Section'
            elif plain_probe.startswith('AL58 · UNIT II · EXPERIMENTAL DESIGN AND DECISION'):
                raw = 'UNIT II · EXPERIMENTAL DESIGN AND DECISION'
                style_name = 'SectionBand'
            elif plain_probe.startswith('UNIT III · MEASUREMENT, TESTING AND DECISION'):
                style_name = 'Unit'

            if script_index == 2 and style_name == 'Unit' and plain_probe.startswith(('UNIT IV ·', 'UNIT V ·')):
                doc.add_page_break()

            if style_name in ('SectionBand', 'Section'):
                para = doc.add_paragraph(style='Heading 2')
                para.paragraph_format.keep_with_next = True
            elif style_name == 'Unit':
                para = doc.add_paragraph(style='Heading 1')
                para.paragraph_format.keep_with_next = True
            elif style_name in ('Q', 'Question'):
                para = doc.add_paragraph(style='Heading 3')
                para.paragraph_format.keep_with_next = True
            elif style_name in ('Sub', 'Subtitle') and plain_probe.startswith('AL58 · UNIT'):
                para = doc.add_paragraph(style='Heading 1')
            elif style_name in ('MainTitle', 'TitleCustom', 'Title'):
                continue
            else:
                para = doc.add_paragraph(style='Normal')

            if style_name in ('SectionBand', 'Section', 'Unit', 'Q', 'Question'):
                para.paragraph_format.keep_together = True
            add_rich_text(para, raw)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.core_properties.title = 'AL58 Research Methodology Worksheets Units I to V'
    doc.core_properties.subject = 'Flood Risk Prediction project worksheets'
    doc.core_properties.author = 'Aman Kundal'
    doc.save(OUT)
    print(OUT)

if __name__ == '__main__':
    main()
