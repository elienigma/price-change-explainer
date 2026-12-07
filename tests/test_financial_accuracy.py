import pytest

def test_product_reconciliation(context):
    s=context['cost_summary']; c=context['components']
    assert s['current_total_myr']-s['historical_total_myr']==pytest.approx(s['total_cost_change_myr'],abs=.00011)
    assert sum(s[k] for k in ['supplier_price_effect_myr','fx_effect_myr','supplier_mix_effect_myr','precision_residual_myr'])==pytest.approx(s['total_cost_change_myr'],abs=.00011)
    for key in ['historical','current']:
        assert sum(x[f'{key}_cost_myr'] for x in c)==pytest.approx(s[f'{key}_total_myr'],abs=.00005*(len(c)+1))
    assert s['cost_change_pct']==pytest.approx(100*s['total_cost_change_myr']/s['historical_total_myr'],abs=.001)

def test_component_reconciliation(context):
    for c in context['components']:
        assert c['current_cost_myr']-c['historical_cost_myr']==pytest.approx(c['cost_change_myr'],abs=.00011)
        assert sum(c[k] for k in ['supplier_price_effect_myr','fx_effect_myr','precision_residual_myr'])==pytest.approx(c['cost_change_myr'],abs=.00021)
        for s in c['suppliers']:
            weight=c['quantity']/c['supplier_count']
            assert s['weighted_price_effect_myr']==pytest.approx(weight*(s['current_normalized_price']-s['historical_normalized_price'])*s['historical_fx_rate'],abs=.00015)
            assert s['weighted_fx_effect_myr']==pytest.approx(weight*s['current_normalized_price']*(s['current_fx_rate']-s['historical_fx_rate']),abs=.00015)
