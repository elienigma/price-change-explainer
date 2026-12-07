
import json
import math
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
DATA_DIR = BASE_DIR / "data" / "processed"
CONTEXT_DIR = OUTPUT_DIR / "ai_context"

CONTEXT_DIR.mkdir(parents=True, exist_ok=True)

products = pd.read_csv(
    OUTPUT_DIR / "product_cost_decomposition.csv",
    dtype={"product_id": str}
)

components = pd.read_csv(
    OUTPUT_DIR / "component_cost_decomposition.csv",
    dtype={
        "product_id": str,
        "component_id": str
    }
)

suppliers = pd.read_csv(
    OUTPUT_DIR / "final_supplier_evidence.csv",
    dtype={
        "product_id": str,
        "component_id": str,
        "vendor_id": str
    }
)

materials = pd.read_csv(
    DATA_DIR / "materials_clean.csv",
    dtype=str
)

material_names = dict(
    zip(materials["MATNR"], materials["MAKTX"])
)

def number(value):

    if pd.isna(value):
        return None

    value = float(value)

    if not math.isfinite(value):
        return None

    return round(value, 8)


def text(value):

    if pd.isna(value):
        return None

    return str(value)


def build_supplier_context(row, quantity, count):

    price_effect = (
        float(row["supplier_price_effect_per_unit"])
        * quantity / count
    )

    fx_effect = (
        float(row["fx_effect_per_unit"])
        * quantity / count
    )

    usable_reason = text(
        row["usable_supplier_reason"]
    )

    return {
        "vendor_id": text(row["vendor_id"]),
        "supplier_name": text(row["supplier"]),
        "currency": text(row["currency"]),

        "historical_normalized_price": number(
            row["normalized_price"]
        ),

        "current_normalized_price": number(
            row["current_normalized_price"]
        ),

        "historical_fx_rate": number(
            row["fx_rate"]
        ),

        "current_fx_rate": number(
            row["current_fx_rate"]
        ),

        "weighted_price_effect_myr": number(
            price_effect
        ),

        "weighted_fx_effect_myr": number(
            fx_effect
        ),

        "evidence_status": text(
            row["final_evidence_status"]
        ),

        "evidence_confidence": text(
            row["evidence_confidence"]
        ),

        "supplier_reported_reason": usable_reason,

        "evidence_source": {
            "file": text(row["reason_source_file"]),
            "sheet": text(row["reason_source_sheet"]),
            "row": text(row["reason_source_row"]),
            "effective_date": text(
                row["reason_effective_date"]
            )
        },

        "historical_source": {
            "file": text(row["source_file"]),
            "sheet": text(row["source_sheet"]),
            "row": text(row["source_row"])
        },

        "current_price_source": {
            "file": "SAP_EXPORT_PRICE_CONDITIONS.csv",
            "vendor_id": text(row["vendor_id"]),
            "material_id": text(row["component_id"]),
            "valid_from": text(row["current_valid_from"])
        }
    }


def build_product_context(product):

    product_id = product["product_id"]

    product_components = components[
        components["product_id"] == product_id
    ].copy()

    product_suppliers = suppliers[
        suppliers["product_id"] == product_id
    ]

    changed = product_suppliers[
        product_suppliers["final_evidence_status"]
        != "NO_PRICE_CHANGE"
    ]

    high = changed[
        changed["evidence_confidence"] == "HIGH"
    ]

    medium = changed[
        changed["evidence_confidence"] == "MEDIUM"
    ]

    usable = changed[
        changed["usable_supplier_reason"].notna()
    ]

    coverage = (
        len(usable) / len(changed) * 100
        if len(changed) else 0
    )

    product_components["absolute_impact"] = (
        product_components["cost_difference_myr"].abs()
    )

    product_components = product_components.sort_values(
        "absolute_impact",
        ascending=False
    )

    component_details = []

    for _, component in product_components.iterrows():

        material = component["component_id"]

        related_suppliers = product_suppliers[
            product_suppliers["component_id"] == material
        ]

        count = int(component["supplier_count"])
        quantity = float(component["old_quantity"])

        if len(related_suppliers) != count:
            raise RuntimeError(
                f"Supplier count mismatch: "
                f"{product_id}/{material}"
            )

        supplier_details = [
            build_supplier_context(
                row, quantity, count
            )
            for _, row in related_suppliers.iterrows()
        ]

        supplier_details.sort(
            key=lambda row: abs(
                row["weighted_price_effect_myr"]
            ),
            reverse=True
        )

        component_details.append({
            "component_id": material,

            "description": text(
                component["description"]
            ),

            "quantity": number(quantity),
            "uom": text(component["uom"]),
            "supplier_count": count,

            "historical_cost_myr": number(
                component["old_extended_cost_myr"]
            ),

            "current_cost_myr": number(
                component["current_extended_cost_myr"]
            ),

            "cost_change_myr": number(
                component["cost_difference_myr"]
            ),

            "supplier_price_effect_myr": number(
                component["supplier_price_effect_myr"]
            ),

            "fx_effect_myr": number(
                component["fx_effect_myr"]
            ),

            "precision_residual_myr": number(
                component["precision_residual_myr"]
            ),

            "dominant_driver": text(
                component["dominant_driver"]
            ),

            "suppliers": supplier_details
        })

    return {
        "company": "Randicor Epic Sdn Bhd",
        "product_id": product_id,

        "product_name": material_names.get(
            product_id, product_id
        ),

        "baseline_date": "2025-12-31",
        "current_costing_date": "2026-12-01",
        "reporting_currency": "MYR",

        "cost_summary": {
            "historical_total_myr": number(
                product["old_total_myr"]
            ),

            "current_total_myr": number(
                product["current_total_myr"]
            ),

            "total_cost_change_myr": number(
                product["actual_cost_change_myr"]
            ),

            "cost_change_pct": number(
                product["cost_change_pct"]
            ),

            "supplier_price_effect_myr": number(
                product["supplier_price_effect_myr"]
            ),

            "fx_effect_myr": number(
                product["fx_effect_myr"]
            ),

            "supplier_mix_effect_myr": number(
                product["supplier_mix_effect_myr"]
            ),

            "precision_residual_myr": number(
                product["precision_residual_myr"]
            )
        },

        "evidence_summary": {
            "total_supplier_records": len(
                product_suppliers
            ),

            "supplier_price_changes": len(changed),
            "high_confidence_reasons": len(high),
            "medium_confidence_reasons": len(medium),
            "usable_reasons": len(usable),

            "unsupported_records": (
                len(changed) - len(usable)
            ),

            "usable_reason_coverage_pct": round(
                coverage, 2
            )
        },

        "methodology": {
            "supplier_costing": "Equal-weight average",

            "price_effect": (
                "Normalized price difference "
                "multiplied by historical FX rate"
            ),

            "fx_effect": (
                "Current normalized price "
                "multiplied by FX rate difference"
            ),

            "quantity_changed": False,
            "supplier_mix_changed": False,

            "evidence_limitation": (
                "Supplier reasons are reported claims, "
                "not independently verified causes. "
                "Medium confidence means the pricing "
                "quantity was inferred from SAP."
            )
        },

        "components": component_details
    }


print("=" * 65)
print("RANDICOR EPIC - AI CONTEXT GENERATION")
print("=" * 65)

index = []

for _, product in products.iterrows():

    context = build_product_context(product)

    product_id = context["product_id"]

    filename = f"{product_id}.json"

    with open(
        CONTEXT_DIR / filename,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            context,
            file,
            indent=2,
            ensure_ascii=False,
            allow_nan=False
        )

    index.append({
        "product_id": product_id,
        "product_name": context["product_name"],
        "context_file": filename
    })

    print(
        f"[OK] {product_id} | "
        f"{context['product_name']} | "
        f"{len(context['components'])} components"
    )

with open(
    CONTEXT_DIR / "index.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        index,
        file,
        indent=2,
        ensure_ascii=False
    )

print("\n--- GENERATION SUMMARY ---")
print(f"Products processed: {len(index)}")
print(f"Component records: {len(components)}")
print(f"Supplier records: {len(suppliers)}")
print(f"Product context files: {len(index)}")

print("\n--- OUTPUT DIRECTORY ---")
print(CONTEXT_DIR)

print("\n[OK] AI context generation completed.")
print("=" * 65)
