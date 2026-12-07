import pandas as pd
import pytest
from conftest import ROOT

def test_global_evidence():
    d=pd.read_csv(ROOT/'outputs'/'final_supplier_evidence.csv')
    assert len(d)==557
    assert d.evidence_confidence.value_counts().to_dict()=={'HIGH':205,'MEDIUM':219,'UNVERIFIED':101,'NOT_APPLICABLE':32}
    assert d.usable_supplier_reason.notna().sum()==424
    assert d.final_evidence_status.eq('PRICE_MISMATCH').sum()==9

def test_product_evidence(context):
    rows=[s for c in context['components'] for s in c['suppliers']]; e=context['evidence_summary']
    assert len(rows)==e['total_supplier_records']
    for level,key in [('HIGH','high_confidence_reasons'),('MEDIUM','medium_confidence_reasons')]:
        assert sum(s['evidence_confidence']==level for s in rows)==e[key]
    assert e['usable_reasons']==e['high_confidence_reasons']+e['medium_confidence_reasons']
    assert e['unsupported_records']+e['usable_reasons']==e['supplier_price_changes']
    assert e['usable_reason_coverage_pct']==pytest.approx(100*e['usable_reasons']/e['supplier_price_changes'],abs=.0051)
    for s in rows:
        if s['evidence_confidence'] in ('HIGH','MEDIUM'):
            assert s['supplier_reported_reason']
            assert all(s['evidence_source'][k] for k in ('file','sheet','row'))
