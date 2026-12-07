
import numpy as np
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

suppliers = pd.read_csv(
    OUTPUT_DIR / "historical_current_supplier_matching.csv",
    dtype={
        "product_id": str,
        "component_id": str,
        "vendor_id": str
    }
)

components = pd.read_csv(
    OUTPUT_DIR / "component_comparison.csv",
    dtype={
        "product_id": str,
        "component_id": str
    }
)

keys = ["product_id", "component_id"]

# Validate supplier matching assumptions.

if not suppliers["matching_status"].eq("MATCHED").all():
    raise RuntimeError(
        "Unmatched suppliers require separate handling."
    )

if suppliers.duplicated(keys + ["vendor_id"]).any():
    raise RuntimeError("Duplicate supplier records.")

if not components["quantity_difference"].eq(0).all():
    raise RuntimeError("Quantity changes require separate handling.")

numeric_columns = [
    "normalized_price",
    "current_normalized_price",
    "fx_rate",
    "current_fx_rate",
    "calculated_myr_per_unit",
    "current_myr_per_unit"
]

for column in numeric_columns:
    suppliers[column] = pd.to_numeric(
        suppliers[column],
        errors="raise"
    )

if not np.isfinite(
    suppliers[numeric_columns].to_numpy()
).all():
    raise RuntimeError("Invalid numerical values.")

# Supplier-level cost decomposition.

suppliers["supplier_price_effect_per_unit"] = (
    suppliers["current_normalized_price"]
    - suppliers["normalized_price"]
) * suppliers["fx_rate"]

suppliers["fx_effect_per_unit"] = (
    suppliers["current_normalized_price"]
    * (
        suppliers["current_fx_rate"]
        - suppliers["fx_rate"]
    )
)

suppliers["supplier_cost_change_per_unit"] = (
    suppliers["current_myr_per_unit"]
    - suppliers["calculated_myr_per_unit"]
)

suppliers["decomposition_check"] = (
    suppliers["supplier_cost_change_per_unit"]
    - suppliers["supplier_price_effect_per_unit"]
    - suppliers["fx_effect_per_unit"]
)

if suppliers["decomposition_check"].abs().max() > 1e-8:
    raise RuntimeError("Supplier decomposition failed.")

# Average supplier contributions for each component.

averages = suppliers.groupby(keys).agg(
    supplier_count=("vendor_id", "size"),
    modeled_old_unit_cost_myr=(
        "calculated_myr_per_unit", "mean"
    ),
    modeled_current_unit_cost_myr=(
        "current_myr_per_unit", "mean"
    ),
    average_price_effect_per_unit=(
        "supplier_price_effect_per_unit", "mean"
    ),
    average_fx_effect_per_unit=(
        "fx_effect_per_unit", "mean"
    )
).reset_index()

report = components.merge(
    averages,
    on=keys,
    how="outer",
    validate="one_to_one",
    indicator=True
)

if not report["_merge"].eq("both").all():
    raise RuntimeError("Component matching failed.")

report = report.drop(columns="_merge")

# Convert unit cost effects into BOM cost effects.

report["supplier_price_effect_myr"] = (
    report["average_price_effect_per_unit"]
    * report["old_quantity"]
)

report["fx_effect_myr"] = (
    report["average_fx_effect_per_unit"]
    * report["old_quantity"]
)

report["supplier_mix_effect_myr"] = 0.0

report["modeled_cost_change_myr"] = (
    report["supplier_price_effect_myr"]
    + report["fx_effect_myr"]
)

report["precision_residual_myr"] = (
    report["cost_difference_myr"]
    - report["modeled_cost_change_myr"]
)

# Identify the largest absolute cost contribution.

effect_columns = [
    "supplier_price_effect_myr",
    "fx_effect_myr",
    "precision_residual_myr"
]

labels = {
    "supplier_price_effect_myr": "SUPPLIER_PRICE",
    "fx_effect_myr": "EXCHANGE_RATE",
    "precision_residual_myr": "PRECISION_RESIDUAL"
}

report["dominant_driver"] = (
    report[effect_columns]
    .abs()
    .idxmax(axis=1)
    .map(labels)
)

report.loc[
    report[effect_columns].abs().max(axis=1) <= 0.0001,
    "dominant_driver"
] = "NEGLIGIBLE_CHANGE"

# Aggregate component effects into product effects.

products = report.groupby("product_id").agg(
    component_count=("component_id", "size"),
    old_total_myr=("old_extended_cost_myr", "sum"),
    current_total_myr=("current_extended_cost_myr", "sum"),
    actual_cost_change_myr=("cost_difference_myr", "sum"),
    supplier_price_effect_myr=(
        "supplier_price_effect_myr", "sum"
    ),
    fx_effect_myr=("fx_effect_myr", "sum"),
    supplier_mix_effect_myr=(
        "supplier_mix_effect_myr", "sum"
    ),
    precision_residual_myr=(
        "precision_residual_myr", "sum"
    )
).reset_index()

products["cost_change_pct"] = (
    products["actual_cost_change_myr"]
    / products["old_total_myr"].replace(0, np.nan)
    * 100
)

products["reconciliation_check"] = (
    products["actual_cost_change_myr"]
    - products["supplier_price_effect_myr"]
    - products["fx_effect_myr"]
    - products["supplier_mix_effect_myr"]
    - products["precision_residual_myr"]
)

products = products.sort_values(
    "actual_cost_change_myr",
    ascending=False
)

# Save analytical reports.

suppliers.to_csv(
    OUTPUT_DIR / "supplier_cost_decomposition.csv",
    index=False,
    float_format="%.10f"
)

report.to_csv(
    OUTPUT_DIR / "component_cost_decomposition.csv",
    index=False,
    float_format="%.10f"
)

products.to_csv(
    OUTPUT_DIR / "product_cost_decomposition.csv",
    index=False,
    float_format="%.10f"
)

print("=" * 65)
print("RANDICOR EPIC - COST CHANGE DECOMPOSITION")
print("=" * 65)

print("\n--- ANALYSIS COVERAGE ---")
print(f"Supplier records: {len(suppliers)}")
print(f"Component records: {len(report)}")
print(f"Products: {len(products)}")

print("\n--- PRODUCT COST DECOMPOSITION ---")

columns = [
    "product_id",
    "actual_cost_change_myr",
    "supplier_price_effect_myr",
    "fx_effect_myr",
    "precision_residual_myr"
]

print(
    products[columns].round(6).to_string(index=False)
)

print("\n--- TOTAL COST EFFECTS ---")
print(
    products[columns[1:]].sum().round(6)
)

print("\n--- DOMINANT COMPONENT DRIVERS ---")
print(report["dominant_driver"].value_counts())

print("\n--- RECONCILIATION CHECKS ---")

print(
    "Maximum supplier decomposition error:",
    suppliers["decomposition_check"].abs().max()
)

print(
    "Maximum component precision residual:",
    report["precision_residual_myr"].abs().max()
)

print(
    "Maximum product reconciliation error:",
    products["reconciliation_check"].abs().max()
)

print("\n--- GENERATED REPORTS ---")
print("[OK] supplier_cost_decomposition.csv")
print("[OK] component_cost_decomposition.csv")
print("[OK] product_cost_decomposition.csv")
print("=" * 65)
