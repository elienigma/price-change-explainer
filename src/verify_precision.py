
import pandas as pd
from reconcile import get_fx

COSTING_DATE = "2026-12-01"
STRICT_TOLERANCE = 0.0001

report = pd.read_csv(
    "outputs/average_cost_verification.csv",
    dtype={"component_id": str, "product_id": str}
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

for _, row in report.iterrows():

    vendor_ids = [
        v.strip()
        for v in str(row["supplier_ids"]).split(",")
    ]

    candidates = active[
        (active["Material"] == row["component_id"])
        & (active["Vendor"].isin(vendor_ids))
    ]

    rounding_errors = []

    for _, supplier in candidates.iterrows():

        rate = get_fx(supplier["Crcy"], fx)
        per = float(supplier["Per"])

        if rate is None or per <= 0:
            continue

        # Maximum rounding error for a price
        # exported to two decimal places.
        error = 0.005 * rate / per

        rounding_errors.append(error)

    difference = abs(row["difference_myr"])

    if (
        not rounding_errors
        or len(rounding_errors) != row["supplier_count"]
        or len(candidates) != row["supplier_count"]
        or candidates["Vendor"].duplicated().any()
        or pd.isna(difference)
    ):
        tolerance = None
        status = "INSUFFICIENT_DATA"

    else:
        tolerance = (
            sum(rounding_errors) / len(rounding_errors)
            + 0.000005
        )

        if difference <= STRICT_TOLERANCE:
            status = "STRICT_MATCH"

        elif difference <= tolerance:
            status = "ROUNDING_COMPATIBLE"

        else:
            status = "UNEXPLAINED"

    result = row.to_dict()

    result.update({
        "absolute_difference_myr": difference,
        "rounding_tolerance_myr": tolerance,
        "precision_status": status
    })

    records.append(result)

result = pd.DataFrame(records)

result.to_csv(
    "outputs/precision_verification.csv",
    index=False
)

print("=" * 60)
print("RANDICOR EPIC - PRICE PRECISION VERIFICATION")
print("=" * 60)

print("\n--- VERIFICATION RESULTS ---")
print(result["precision_status"].value_counts())

compatible = result[
    result["precision_status"].isin([
        "STRICT_MATCH",
        "ROUNDING_COMPATIBLE"
    ])
]

print("\n--- RECONCILIATION COVERAGE ---")
print(f"Total records: {len(result)}")
print(f"Compatible records: {len(compatible)}")
print(f"Coverage: {len(compatible)/len(result)*100:.2f}%")

print("\n--- UNEXPLAINED RECORDS ---")

unexplained = result[
    ~result["precision_status"].isin([
        "STRICT_MATCH",
        "ROUNDING_COMPATIBLE"
    ])
]

columns = [
    "product_id",
    "component_id",
    "absolute_difference_myr",
    "rounding_tolerance_myr",
    "precision_status"
]

if unexplained.empty:
    print("No unexplained records.")
else:
    print(unexplained[columns].to_string(index=False))

print("\n[OK] precision_verification.csv")
print("=" * 60)
