import pytest
from conftest import ROOT, IDS
from explain import load_context, build_prompt
import json

def test_context_inventory():
    assert sorted(p.stem for p in (ROOT/'outputs'/'ai_context').glob('*.json') if p.stem.isdigit())==IDS

def test_context_schema(context):
    assert context['product_id'] in IDS
    assert context['reporting_currency']=='MYR'
    assert context['baseline_date']=='2025-12-31'
    assert context['current_costing_date']=='2026-12-01'
    assert len({c['component_id'] for c in context['components']})==len(context['components'])
    for c in context['components']:
        assert c['supplier_count']==len(c['suppliers'])>0
        assert len({s['vendor_id'] for s in c['suppliers']})==c['supplier_count']
    assert json.loads(build_prompt(context).split('PRODUCT DATA:\n',1)[1])==context
@pytest.mark.parametrize('bad',['../200001','abc','999999'])
def test_invalid_product(bad):
    with pytest.raises(ValueError): load_context(bad)
