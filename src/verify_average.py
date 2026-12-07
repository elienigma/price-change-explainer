
import pandas as pd
from reconcile import get_fx, number

COSTING_DATE = "2026-12-01"
TOLERANCE = 0.0001

components = pd.read_csv(
    "outputs/component_comparison.csv",
    dtype=str
)

prices = pd.read_csv(
    "data/processed/price_conditions_clean.csv",
    dtype=str
)

fx = pd.read_csv(
    "data/processed/exchange_rates_clean.csv",
    dtype=str
)

active = prices[
    (prices["Valid from"] <= COSTING_DATE)
    & (prices["Valid to"] >= COSTING_DATE)
]

records = []

for _, component in components.iterrows():

    material = component["component_id"]

    actual = number(
        component["current_unit_cost_myr"]
    )

    candidates = active[
        (active["Material"] == material)
        & (active["UoM"] == component["uom"])
    ]

    costs = []
    vendor_ids = []

    for _, sap in candidates.iterrows():

        price = number(sap["Net price"])
        per = number(sap["Per"])
        rate = get_fx(sap["Crcy"], fx)

        if (
            price is None
            or price < 0
            or per is None
            or per <= 0
            or rate is None
        ):
            continue

        costs.append(price / per * rate)
        vendor_ids.append(sap["Vendor"])

    average = None
    difference = None

    if not costs:
        status = "NO_SUPPLIER_PRICE"

    elif len(costs) != len(candidates):
        status = "INCOMPLETE_SUPPLIER_DATA"

    elif len(vendor_ids) != len(set(vendor_ids)):
        status = "DUPLICATE_ACTIVE_VENDOR"

    elif actual is None:
        status = "INVALID_BOM_COST"

    else:
        average = sum(costs) / len(costs)
        difference = actual - average

        if abs(difference) <= TOLERANCE:
            status = "AVERAGE_MATCH"
        else:
            status = "AVERAGE_MISMATCH"

    records.append({
        "product_id": component["product_id"],
        "component_id": material,
        "description": component["description"],
        "supplier_count": len(costs),
        "supplier_ids": ", ".join(vendor_ids),
        "actual_unit_cost_myr": actual,
        "average_supplier_cost_myr": average,
        "difference_myr": difference,
        "status": status
    })

report = pd.DataFrame(records)

report.to_csv(
    "outputs/average_cost_verification.csv",
    index=False
)

print("=" * 65)
print("RANDICOR EPIC - AVERAGE SUPPLIER COST VERIFICATION")
print("=" * 65)

print("\n--- RECONCILIATION RESULTS ---")
print(report["status"].value_counts().to_string())

matched = report[
    report["status"] == "AVERAGE_MATCH"
]

print("\n--- RECONCILIATION COVERAGE ---")
print(f"Total BOM records: {len(report)}")
print(f"Matched records: {len(matched)}")

print(
    f"Coverage: "
    f"{len(matched) / len(report) * 100:.2f}%"
)

print("\n--- SUPPLIERS PER COMPONENT ---")
print(
    report["supplier_count"]
    .value_counts()
    .sort_index()
    .to_string()
)

print("\n--- MAXIMUM COST DISCREPANCY ---")
print(report["difference_myr"].abs().max())

print("\n--- SAMPLE CALCULATIONS ---")

columns = [
    "product_id",
    "component_id",
    "supplier_count",
    "actual_unit_cost_myr",
    "average_supplier_cost_myr",
    "difference_myr",
    "status"
]

print(
    report[columns].head(15).to_string(
        index=False,
        float_format=lambda x: f"{x:.6f}"
    )
)

print("\n--- UNMATCHED RECORDS ---")

unmatched = report[
    report["status"] != "AVERAGE_MATCH"
]

if unmatched.empty:
    print("All BOM records successfully reconciled.")
else:
    print(
        unmatched[columns].head(30).to_string(
            index=False
        )
    )

print("\n[OK] average_cost_verification.csv")
print("=" * 65)
