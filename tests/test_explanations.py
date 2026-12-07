from explain import practice_explanation

def test_practice_report(context):
    r=practice_explanation(context)
    assert r==practice_explanation(context)
    for heading in ['EXECUTIVE SUMMARY','COST CHANGE BREAKDOWN','TOP FIVE COMPONENT COST DRIVERS','SUPPLIER-REPORTED EXPLANATIONS','EVIDENCE LIMITATIONS','RECOMMENDED PROCUREMENT ACTIONS']:
        assert heading in r
    assert context['product_id'] in r
    for key in ['historical_total_myr','current_total_myr']:
        assert f"{context['cost_summary'][key]:.4f}" in r
    for c in sorted(context['components'],key=lambda c:abs(c['cost_change_myr']),reverse=True)[:5]:
        assert c['component_id'] in r
