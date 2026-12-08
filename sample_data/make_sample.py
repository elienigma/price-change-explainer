"""Generate one synthetic Scenario 1 GUI demonstration product.

These data are FICTIONAL and UI-only. They do not reproduce the full SAP/Excel
source pipeline, and must never be scored as a held-out financial evaluation.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

# ID, description, BOM quantity, supplier records:
# vendor, name, currency, historical price, current price, old FX, current FX,
# supplier-reported illustrative reason, evidence confidence.
SPEC = [
    ("900101", "DEMO HEATING COIL", 2.0, [
        ("900001", "Sample Local Metals", "MYR", 10.0, 11.0, 1.0, 1.0,
         "Copper input cost increased (illustrative claim)", "HIGH"),
        ("900002", "Sample Offshore Parts", "USD", 2.5, 3.0, 4.0, 4.4,
         "Copper and freight costs rose (illustrative claim)", "MEDIUM"),
    ]),
    ("900102", "DEMO PLASTIC HOUSING", 1.0, [
        ("900003", "Sample Polymer Works", "MYR", 20.0, 21.8, 1.0, 1.0,
         "Resin input price increased (illustrative claim)", "HIGH"),
    ]),
    ("900103", "DEMO POWER SWITCH", 1.0, [
        ("900004", "Sample Controls", "MYR", 10.0, 9.0, 1.0, 1.0,
         None, "UNVERIFIED"),
    ]),
]


def _csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def build_sample(repo_root: Path) -> Path:
    """Write synthetic source-reference CSVs and matching app-readable JSON."""
    root = repo_root / "sample_data"
    quotes, history, sap, components = [], [], [], []
    previous_total = current_total = price_total = fx_total = 0.0
    high = medium = missing = supplier_count = 0

    for material_id, description, quantity, records in SPEC:
        n = len(records)
        old_cost = new_cost = price_effect = fx_effect = 0.0
        supplier_items = []

        for vendor, supplier_name, currency, old, new, old_fx, new_fx, reason, conf in records:
            supplier_count += 1
            row = supplier_count + 1  # first line of each CSV is its header
            price = (new - old) * old_fx * quantity / n
            fx = new * (new_fx - old_fx) * quantity / n
            old_cost += old * old_fx * quantity / n
            new_cost += new * new_fx * quantity / n
            price_effect += price
            fx_effect += fx
            high += int(conf == "HIGH")
            medium += int(conf == "MEDIUM")
            missing += int(conf == "UNVERIFIED")

            quotes.append(dict(material_id=material_id, vendor_id=vendor,
                               supplier_name=supplier_name, currency=currency,
                               quoted_unit_price=new, reason=reason or "",
                               effective_date="2026-09-01"))
            history.append(dict(material_id=material_id, vendor_id=vendor,
                                historical_normalized_unit_price=old,
                                currency=currency, fx_rate_to_myr=old_fx))
            sap.append(dict(material_id=material_id, vendor_id=vendor,
                            current_normalized_unit_price=new,
                            currency=currency, fx_rate_to_myr=new_fx,
                            valid_from="2026-09-01"))

            evidence_status = {
                "HIGH": "EXACT_MATCH_REASON_PRESENT",
                "MEDIUM": "INFERRED_UNIT_REASON_PRESENT",
                "UNVERIFIED": "REASON_MISSING",
            }[conf]
            supplier_items.append({
                "vendor_id": vendor, "supplier_name": supplier_name,
                "currency": currency,
                "historical_normalized_price": old,
                "current_normalized_price": new,
                "historical_fx_rate": old_fx, "current_fx_rate": new_fx,
                "weighted_price_effect_myr": round(price, 6),
                "weighted_fx_effect_myr": round(fx, 6),
                "evidence_status": evidence_status,
                "evidence_confidence": conf,
                "supplier_reported_reason": reason,
                "evidence_source": {
                    "file": "DEMO_QUOTES.csv",
                    "sheet": "CSV (synthetic)", "row": row,
                    "effective_date": "2026-09-01",
                },
                "historical_source": {
                    "file": "DEMO_HISTORICAL.csv",
                    "sheet": "CSV (synthetic)", "row": row,
                },
                "current_price_source": {
                    "file": "DEMO_SAP_PRICE_CONDITIONS.csv",
                    "material_id": material_id, "vendor_id": vendor,
                    "row": row, "valid_from": "2026-09-01",
                },
            })

        previous_total += old_cost
        current_total += new_cost
        price_total += price_effect
        fx_total += fx_effect
        components.append({
            "component_id": material_id, "description": description,
            "quantity": quantity, "uom": "EA", "supplier_count": n,
            "historical_cost_myr": round(old_cost, 6),
            "current_cost_myr": round(new_cost, 6),
            "cost_change_myr": round(new_cost - old_cost, 6),
            "supplier_price_effect_myr": round(price_effect, 6),
            "fx_effect_myr": round(fx_effect, 6),
            "precision_residual_myr": 0.0,
            "dominant_driver": "SUPPLIER_PRICE" if abs(price_effect) >= abs(fx_effect) else "FX",
            "suppliers": supplier_items,
        })

    assert abs(previous_total - 50.0) < 1e-9
    assert abs(current_total - 55.0) < 1e-9
    assert abs(price_total - 3.8) < 1e-9
    assert abs(fx_total - 1.2) < 1e-9
    change = current_total - previous_total
    residual = change - price_total - fx_total
    assert abs(residual) < 1e-9

    _csv(root / "company_files" / "DEMO_QUOTES.csv", quotes)
    _csv(root / "company_files" / "DEMO_HISTORICAL.csv", history)
    _csv(root / "exports" / "DEMO_SAP_PRICE_CONDITIONS.csv", sap)

    context = {
        "company": "RANDICOR EPIC — FICTIONAL DEMONSTRATION ONLY",
        "product_id": "900001",
        "product_name": "DEMO KETTLE 1.0L (SYNTHETIC)",
        "baseline_date": "2025-12-31",
        "current_costing_date": "2026-12-01",
        "reporting_currency": "MYR",
        "cost_summary": {
            "historical_total_myr": round(previous_total, 6),
            "current_total_myr": round(current_total, 6),
            "total_cost_change_myr": round(change, 6),
            "cost_change_pct": round(change * 100 / previous_total, 6),
            "supplier_price_effect_myr": round(price_total, 6),
            "fx_effect_myr": round(fx_total, 6),
            "supplier_mix_effect_myr": 0.0,
            "precision_residual_myr": round(residual, 6),
        },
        "evidence_summary": {
            "total_supplier_records": supplier_count,
            "supplier_price_changes": supplier_count,
            "high_confidence_reasons": high,
            "medium_confidence_reasons": medium,
            "usable_reasons": high + medium,
            "unsupported_records": missing,
            "usable_reason_coverage_pct": round((high + medium) * 100 / supplier_count, 2),
        },
        "methodology": {
            "supplier_costing": "Equal-weight supplier average on synthetic inputs",
            "price_effect": "Normalized price difference × historical FX × BOM quantity / suppliers",
            "fx_effect": "Current normalized price × FX difference × BOM quantity / suppliers",
            "quantity_changed": False,
            "supplier_mix_changed": False,
            "evidence_limitation": "Synthetic records only; supplier reasons are illustrative claims. Medium confidence denotes an inferred price basis.",
        },
        "components": components,
    }

    target = root / "ai_context" / "900001.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(context, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--install", action="store_true",
                        help="Copy synthetic product context into outputs/ai_context for desktop GUI")
    opts = parser.parse_args()
    repo_root = Path(__file__).resolve().parents[1]
    generated = build_sample(repo_root)
    print("Generated fictional demo context:", generated)
    if opts.install:
        target = repo_root / "outputs" / "ai_context" / "900001.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(generated.read_bytes())
        print("Installed UI-only context:", target)
    print("NOTE: Not a full SAP CSV/TXT + Excel ingestion sample; use authorized full case for those tests.")


if __name__ == "__main__":
    main()
