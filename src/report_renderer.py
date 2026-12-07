"""Display-only formatting for the procurement report."""
import re

SECTION = re.compile(r'^\s*(?:#{1,6}\s+)?[1-6]\.\s+(?:EXECUTIVE SUMMARY|COST CHANGE BREAKDOWN|TOP FIVE COMPONENT COST DRIVERS|SUPPLIER-REPORTED EXPLANATIONS|EVIDENCE LIMITATIONS|RECOMMENDED PROCUREMENT ACTIONS)\s*$', re.I)
INLINE = re.compile(r'(\*\*[^*]+\*\*|(?<!\*)\*[^*\n]+\*(?!\*)|`[^`]+`)')

def cells(line):
    return [x.strip() for x in line.strip().strip('|').split('|')]

def table_separator(line):
    return '|' in line and all(re.fullmatch(r':?-{3,}:?', x) for x in cells(line))

def plain(text):
    return INLINE.sub(lambda m: m.group()[2:-2] if m.group().startswith('**') else m.group()[1:-1], text)

def blocks(text):
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if '|' in line and i+1 < len(lines) and table_separator(lines[i+1]) and len(cells(line)) == len(cells(lines[i+1])):
            rows = [cells(line)]
            i += 2
            while i < len(lines) and '|' in lines[i] and len(cells(lines[i])) == len(rows[0]):
                rows.append(cells(lines[i])); i += 1
            yield 'table', rows
            continue
        if SECTION.match(line) or re.match(r'^#{1,6}\s+', line):
            yield 'heading', re.sub(r'^\s*#{1,6}\s+', '', line)
        elif line.startswith('PRACTICE MODE -'):
            yield 'heading', line
        else:
            yield 'body', re.sub(r'^(\s*)[-*]\s+', r'\1• ', line)
        i += 1

def render_report(box, text):
    box.configure(state='normal')
    try:
        box.delete('1.0', 'end')
        # CTkTextbox supports text tags; no HTML or executable content.
        box.tag_config('report_heading', foreground='#60A5FA', spacing1=12, spacing3=6)
        box.tag_config('report_bold', foreground='#FFFFFF')
        box.tag_config('report_italic', foreground='#CBD5E1')
        box.tag_config('report_table', foreground='#E2E8F0', lmargin1=12, lmargin2=12, spacing3=3)
        box.tag_config('report_table_title', foreground='#93C5FD', spacing1=8, spacing3=4)
        # CTkTextbox rejects tag fonts in some releases. Use its underlying
        # Tk text widget for font styling, with a public-tag fallback.
        native = getattr(box, '_textbox', None)
        if native is not None:
            native.tag_configure('report_heading', font=('Segoe UI', 16, 'bold'))
            native.tag_configure('report_bold', font=('Segoe UI', 13, 'bold'))
            native.tag_configure('report_italic', font=('Segoe UI', 13, 'italic'))
            native.tag_configure('report_table_title', font=('Segoe UI', 13, 'bold'))
        def inline(line):
            pos = 0
            for m in INLINE.finditer(line):
                box.insert('end', line[pos:m.start()])
                token = m.group()
                tag = 'report_bold' if token.startswith('**') else 'report_italic'
                box.insert('end', plain(token), tag)
                pos = m.end()
            box.insert('end', line[pos:]+'\n')
        for kind, value in blocks(text):
            if kind == 'heading':
                box.insert('end', plain(value)+'\n', 'report_heading')
            elif kind == 'table':
                headers = [plain(x) for x in value[0]]
                # Responsive stacked table rows: no clipped wide columns.
                for row in value[1:]:
                    box.insert('end', f'{headers[0]}: {plain(row[0])}\n', 'report_table_title')
                    for label, cell in zip(headers[1:], row[1:]):
                        box.insert('end', f'{label}: {plain(cell)}\n', 'report_table')
                if len(value) == 1:
                    box.insert('end', ' | '.join(headers)+'\n')
            else:
                inline(value)
        box.see('1.0')
    finally:
        box.configure(state='disabled')
