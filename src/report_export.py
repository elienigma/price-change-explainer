"""Procurement report exports. Uses the same parser as the desktop renderer."""
import re
from pathlib import Path
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle, KeepTogether
from report_renderer import blocks, plain, INLINE, SECTION

NAVY = '#1E3A5F'
BLUE = '#2563EB'

def normalize_report(text):
    return re.sub(r'(?m)(Row:\s*\d+)\.0\b', r'\1', text)

def parsed(text):
    return [(kind, value) for kind, value in blocks(normalize_report(text))
            if not (kind == 'body' and value.strip() and set(value.strip()) == {'='})]

def groups(text):
    """Keep contiguous short body records together, without merging sections."""
    pending = []
    for kind, value in parsed(text):
        if kind != 'body' or not value.strip() or re.match(r'^\s*(?:Supplier:|Component:|\d+\.\s)', value):
            if pending:
                yield 'body', pending
                pending = []
            if kind != 'body':
                yield kind, value
                continue
            if not value.strip():
                continue
        pending.append(value)
    if pending:
        yield 'body', pending

def pdf_inline(text):
    out = []
    pos = 0
    for m in INLINE.finditer(text):
        out.append(escape(text[pos:m.start()]))
        token = m.group()
        tag = 'b' if token.startswith('**') else 'i' if token.startswith('*') else None
        content = escape(plain(token))
        out.append(f'<{tag}>{content}</{tag}>' if tag else content)
        pos = m.end()
    out.append(escape(text[pos:]))
    return ''.join(out)

def wide(items):
    return any(k == 'table' and len(v[0]) >= 6 for k, v in items)

def widths(rows, width):
    weights = [max(1.0, min(3.0, max(len(plain(r[i])) for r in rows)/18)) for i in range(len(rows[0]))]
    return [width*w/sum(weights) for w in weights]

def export_pdf(destination, text):
    items = list(groups(text))
    page = landscape(A4) if wide(items) else A4
    doc = SimpleDocTemplate(str(destination), pagesize=page, leftMargin=40, rightMargin=40, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    styles['Title'].textColor = colors.HexColor(NAVY)
    styles['Heading2'].textColor = colors.HexColor(BLUE)
    styles['BodyText'].fontSize = 10
    styles['BodyText'].leading = 13
    styles['BodyText'].spaceAfter = 2
    cell = ParagraphStyle('Cell', parent=styles['BodyText'], fontSize=8, leading=10, spaceAfter=0)
    head = ParagraphStyle('CellHeader', parent=cell, textColor=colors.white, fontName='Helvetica-Bold')
    story = []
    for kind, value in items:
        if kind == 'table':
            rows = [[Paragraph(pdf_inline(x), head if i == 0 else cell) for x in row] for i,row in enumerate(value)]
            table = LongTable(rows, colWidths=widths(value, doc.width-12), repeatRows=1, splitInRow=1)
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(NAVY)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#EFF4FA')]),('VALIGN',(0,0),(-1,-1),'TOP'),('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#CBD5E1')),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]))
            story.extend([table, Spacer(1,8)])
        elif kind == 'heading':
            story.append(Paragraph(pdf_inline(value), styles['Heading2']))
        else:
            parts = []
            for line in value:
                line = line.strip()
                style = styles['Title'] if line == 'RANDICOR EPIC SDN BHD' else styles['BodyText']
                parts.append(Paragraph(pdf_inline(line), style))
            if len(parts) <= 10 and sum(len(x) for x in value) < 1800:
                story.append(KeepTogether(parts))
            else:
                story.extend(parts)
            story.append(Spacer(1,5))
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica',8)
        canvas.setFillColor(colors.HexColor(NAVY))
        canvas.drawString(40,24,'Randicor Epic | Procurement Analysis')
        canvas.drawRightString(page[0]-40,24,f'Page {doc.page}')
        canvas.restoreState()
    doc.build(story,onFirstPage=footer,onLaterPages=footer)

def word_inline(p, text):
    pos = 0
    for m in INLINE.finditer(text):
        p.add_run(text[pos:m.start()])
        token = m.group()
        run = p.add_run(plain(token))
        run.bold = token.startswith('**')
        run.italic = token.startswith('*') and not run.bold
        pos = m.end()
    p.add_run(text[pos:])

def export_word(destination, text):
    items = list(groups(text))
    doc = Document()
    sec = doc.sections[0]
    page = landscape(A4) if wide(items) else A4
    sec.page_width, sec.page_height = Pt(page[0]), Pt(page[1])
    sec.left_margin = sec.right_margin = Pt(40)
    sec.top_margin = sec.bottom_margin = Pt(42)
    normal = doc.styles['Normal']
    normal.font.name = 'Calibri'
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(3)
    normal.paragraph_format.line_spacing = 1.05
    doc.styles['Heading 1'].font.color.rgb = RGBColor.from_string('2563EB')
    footer = sec.footer.paragraphs[0]
    footer.add_run('Randicor Epic | Procurement Analysis    •    Page ')
    field = OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)
    for kind,value in items:
        if kind == 'heading':
            word_inline(doc.add_heading(level=1), value)
        elif kind == 'table':
            table = doc.add_table(rows=0, cols=len(value[0]))
            table.style = 'Table Grid'
            table.autofit = False
            ws = widths(value,page[0]-80)
            for col,w in zip(table.columns,ws): col.width = Pt(w)
            for i,row in enumerate(value):
                tr = table.add_row()
                props = tr._tr.get_or_add_trPr()
                if i == 0: props.append(OxmlElement('w:tblHeader'))
                for j,(c,x) in enumerate(zip(tr.cells,row)):
                    c.width = Pt(ws[j])
                    p = c.paragraphs[0]; word_inline(p,x)
                    for run in p.runs:
                        run.font.size = Pt(8)
                        if i == 0:
                            run.bold = True; run.font.color.rgb = RGBColor(255,255,255)
                    if i == 0 or i%2 == 1:
                        shade = OxmlElement('w:shd'); shade.set(qn('w:fill'),'1E3A5F' if i==0 else 'EFF4FA'); c._tc.get_or_add_tcPr().append(shade)
        else:
            for i,line in enumerate(value):
                line = line.strip()
                if line == 'RANDICOR EPIC SDN BHD': p = doc.add_heading(level=0)
                elif line.startswith('• '): p = doc.add_paragraph(style='List Bullet'); line = line[2:]
                else: p = doc.add_paragraph()
                word_inline(p,line)
                if len(value)<=10 and sum(map(len,value))<1800:
                    p.paragraph_format.keep_with_next = i < len(value)-1
            p.paragraph_format.space_after = Pt(7)
    doc.save(str(destination))

def markdown(text):
    lines = []
    for line in normalize_report(text).splitlines():
        if line.strip() and set(line.strip()) == {'='}: lines.append('---')
        elif line == 'RANDICOR EPIC SDN BHD': lines.append('# '+line)
        elif SECTION.match(line) and not line.lstrip().startswith('#'): lines.append('## '+line.strip())
        else: lines.append(line)
    return '\n'.join(lines)+'\n'

def export_report(destination, text):
    destination = Path(destination)
    text = normalize_report(text)
    ext = destination.suffix.lower()
    if ext == '.pdf': export_pdf(destination,text)
    elif ext == '.docx': export_word(destination,text)
    elif ext == '.md': destination.write_text(markdown(text),encoding='utf-8')
    elif ext == '.txt': destination.write_text(text,encoding='utf-8')
    else: raise ValueError('Unsupported report format.')
