import pytest
from docx import Document
from report_export import export_report
from report_renderer import blocks
TEXT='RANDICOR EPIC SDN BHD\n\n1. EXECUTIVE SUMMARY\n**Cost:** RM 58.0214\nRow: 26.0\n\n| Metric | MYR |\n| --- | --- |\n| Price | 3.0802 |\n'
@pytest.mark.parametrize('ext',['pdf','docx','md','txt'])
def test_export(tmp_path,ext):
    p=tmp_path/f'report.{ext}'; export_report(p,TEXT)
    assert p.stat().st_size>0
    if ext=='pdf': assert p.read_bytes().startswith(b'%PDF-')
    elif ext=='docx':
        d=Document(p); assert d.tables[0].cell(1,1).text=='3.0802'; assert '58.0214' in '\n'.join(x.text for x in d.paragraphs)
    else:
        t=p.read_text(encoding='utf-8'); assert '58.0214' in t and 'Row: 26.0' not in t and '3.0802' in t

def test_parser():
    assert ('table',[['Metric','MYR'],['Price','3.0802']]) in list(blocks(TEXT))

def test_unsupported(tmp_path):
    with pytest.raises(ValueError): export_report(tmp_path/'report.xyz',TEXT)
