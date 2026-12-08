"""Source-only regression of the explicitly fictional GUI demo fixture."""
import importlib.util
import json
from pathlib import Path


def test_fictional_sample_costs_and_missing_reason(tmp_path):
    script = Path(__file__).resolve().parents[1] / "sample_data" / "make_sample.py"
    spec = importlib.util.spec_from_file_location("randicor_demo_generator", script)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    out = module.build_sample(tmp_path)
    obj = json.loads(out.read_text(encoding="utf-8"))
    total = obj["cost_summary"]
    assert obj["product_id"] == "900001"
    assert total["historical_total_myr"] == 50
    assert total["current_total_myr"] == 55
    assert total["supplier_price_effect_myr"] == 3.8
    assert total["fx_effect_myr"] == 1.2
    assert abs(total["total_cost_change_myr"] - total["supplier_price_effect_myr"] - total["fx_effect_myr"]) < 1e-9
    suppliers = [s for c in obj["components"] for s in c["suppliers"]]
    assert len(suppliers) == 4
    assert sum(s["supplier_reported_reason"] is None for s in suppliers) == 1
    assert sum(s["evidence_confidence"] == "MEDIUM" for s in suppliers) == 1
    for s in suppliers:
        row = s["evidence_source"]["row"]
        assert row >= 2
    assert (tmp_path / "sample_data" / "company_files" / "DEMO_QUOTES.csv").exists()
