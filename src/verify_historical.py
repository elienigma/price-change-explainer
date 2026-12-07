
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

TOLERANCE = 0.0001

suppliers = pd.read_csv(
    DATA_DIR / "historical_suppliers_clean.csv",
    dtype={"product_id": str, "component_id": str}
)

bom = pd.read_csv(
    DATA_DIR / "old_bom_clean.csv",
    dtype={"product_id": str, "component_id": str}
)

keys = ["product_id", "component_id"]

# Verify individual supplier currency conversions.

suppliers["conversion_difference_myr"] = (
    suppliers["reported_myr_per_unit"]
    - suppliers["calculated_myr_per_unit"]
)

suppliers["conversion_status"] = (
    suppliers["conversion_difference_myr"]
    .abs()
    .le(TOLERANCE)
    .map({
        True: "MATCH",
        False: "MISMATCH"
    })
)

# Calculate historical average supplier costs.

averages = suppliers.groupby(keys).agg(
    supplier_count=("supplier", "size"),
    reported_supplier_average_myr=(
        "reported_myr_per_unit", "mean"
    ),
    calculated_supplier_average_myr=(
        "calculated_myr_per_unit", "mean"
    )
).reset_index()

report = bom.merge(
    averages,
    on=keys,
    how="outer",
    validate="one_to_one",
    indicator=True
)

report["reported_average_difference_myr"] = (
    report["old_unit_cost_myr"]
    - report["reported_supplier_average_myr"]
)

report["calculated_average_difference_myr"] = (
    report["old_unit_cost_myr"]
    - report["calculated_supplier_average_myr"]
)

def classify(row):

    if row["_merge"] != "both":
        return "MISSING_COMPONENT"

    if pd.isna(row["calculated_average_difference_myr"]):
        return "MISSING_COST"

    if abs(
        row["calculated_average_difference_myr"]
    ) <= TOLERANCE:
        return "STRICT_MATCH"

    return "MISMATCH"

report["reconciliation_status"] = report.apply(
    classify,
    axis=1
)

suppliers.to_csv(
    OUTPUT_DIR / "historical_supplier_verification.csv",
    index=False
)

report.to_csv(
    OUTPUT_DIR / "historical_cost_verification.csv",
    index=False
)

print("=" * 65)
print("RANDICOR EPIC - HISTORICAL COST VERIFICATION")
print("=" * 65)

print("\n--- SUPPLIER CONVERSION VERIFICATION ---")
print(suppliers["conversion_status"].value_counts())

print("\n--- MAXIMUM SUPPLIER CONVERSION ERROR ---")
print(
    suppliers["conversion_difference_myr"]
    .abs().max()
)

print("\n--- HISTORICAL BOM RECONCILIATION ---")
print(
    report["reconciliation_status"].value_counts()
)

matched = report[
    report["reconciliation_status"] == "STRICT_MATCH"
]

print("\n--- RECONCILIATION COVERAGE ---")
print(f"Total BOM records: {len(report)}")
print(f"Matched records: {len(matched)}")
print(f"Coverage: {len(matched)/len(report)*100:.2f}%")

print("\n--- MAXIMUM AVERAGE COST DISCREPANCY ---")
print(
    report["calculated_average_difference_myr"]
    .abs().max()
)

columns = [
    "product_id",
    "component_id",
    "supplier_count",
    "old_unit_cost_myr",
    "calculated_supplier_average_myr",
    "calculated_average_difference_myr",
    "reconciliation_status"
]

print("\n--- SAMPLE RESULTS ---")
print(
    report[columns].head(15).to_string(
        index=False
    )
)

print("\n--- UNMATCHED RECORDS ---")

unmatched = report[
    report["reconciliation_status"] != "STRICT_MATCH"
]

if unmatched.empty:
    print("All historical BOM records reconciled.")
else:
    print(
        unmatched[columns].to_string(index=False)
    )

print("\n--- GENERATED REPORTS ---")
print("[OK] historical_supplier_verification.csv")
print("[OK] historical_cost_verification.csv")
print("=" * 65)
