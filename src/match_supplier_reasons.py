
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

COSTING_DATE = "2026-12-01"
BASELINE_DATE = "2025-12-31"

suppliers = pd.read_csv(
    OUTPUT_DIR / "supplier_cost_decomposition.csv",
    dtype=str
)

evidence = pd.read_csv(
    OUTPUT_DIR / "supplier_identity_mapping.csv",
    dtype=str
)

# Exclude future prices and pending replies.

eligible = evidence[
    evidence["vendor_id"].notna()
    & evidence["new_price"].notna()
    & evidence["pending_reply"].str.lower().eq("false")
    & (evidence["effective_date"] <= COSTING_DATE)
    & (evidence["effective_date"] > BASELINE_DATE)
].copy()

records = []

for _, supplier in suppliers.iterrows():

    result = supplier.to_dict()

    result.update({
        "reason_status": "NO_EVIDENCE",
        "supplier_reason": None,
        "reason_source_file": None,
        "reason_source_sheet": None,
        "reason_source_row": None,
        "reason_effective_date": None,
        "evidence_normalized_price": None,
        "evidence_price_difference": None
    })

    old_price = float(supplier["normalized_price"])
    new_price = float(
        supplier["current_normalized_price"]
    )

    price_effect = float(
        supplier["supplier_price_effect_per_unit"]
    )

    if abs(price_effect) <= 1e-8:

        result["reason_status"] = "NO_PRICE_CHANGE"
        records.append(result)
        continue

    candidates = eligible[
        (eligible["material_id"] == supplier["component_id"])
        & (eligible["vendor_id"] == supplier["vendor_id"])
        & (
            eligible["effective_date"]
            == supplier["current_valid_from"]
        )
        & (
            eligible["currency"]
            == supplier["current_currency"]
        )
    ]

    if candidates.empty:

        result["reason_status"] = "NO_MATCHING_EVIDENCE"

    elif len(candidates) > 1:

        result["reason_status"] = "AMBIGUOUS_EVIDENCE"

    else:

        row = candidates.iloc[0]

        result.update({
            "supplier_reason": row["reason"],
            "reason_source_file": row["source_file"],
            "reason_source_sheet": row["source_sheet"],
            "reason_source_row": row["source_row"],
            "reason_effective_date": row["effective_date"]
        })

        if pd.isna(row["price_per"]):

            result["reason_status"] = "PRICE_UNIT_UNKNOWN"

        else:

            quoted_per = float(row["price_per"])
            quoted_price = float(row["new_price"])

            if quoted_per <= 0:

                result["reason_status"] = "INVALID_PRICE_UNIT"

            else:

                normalized_quote = quoted_price / quoted_per

                difference = abs(
                    normalized_quote - new_price
                )

                # SAP prices are exported to two decimals.
                sap_per = float(
                    supplier["current_price_per"]
                )

                tolerance = 0.005 / sap_per + 1e-10

                result.update({
                    "evidence_normalized_price": normalized_quote,
                    "evidence_price_difference": difference
                })

                if difference > tolerance:

                    result["reason_status"] = "PRICE_MISMATCH"

                elif (
                    pd.isna(row["reason"])
                    or not str(row["reason"]).strip()
                ):

                    result["reason_status"] = "REASON_MISSING"

                else:

                    result["reason_status"] = "PRICE_VERIFIED_REASON_PRESENT"

    records.append(result)

report = pd.DataFrame(records)

report.to_csv(
    OUTPUT_DIR / "supplier_reason_evidence.csv",
    index=False
)

verified = report[
    report["reason_status"]
    == "PRICE_VERIFIED_REASON_PRESENT"
]

changed = report[
    report["reason_status"] != "NO_PRICE_CHANGE"
]

print("=" * 65)
print("RANDICOR EPIC - MULTI-SUPPLIER EVIDENCE MATCHING")
print("=" * 65)

print("\n--- ANALYSIS COVERAGE ---")
print(f"Supplier records: {len(report)}")
print(f"Supplier price changes: {len(changed)}")
print(f"Price-verified reasons: {len(verified)}")

print("\n--- EVIDENCE STATUS ---")
print(report["reason_status"].value_counts())

print("\n--- VERIFIED REASON COVERAGE ---")

coverage = (
    len(verified) / len(changed) * 100
    if len(changed) else 0
)

print(f"Coverage: {coverage:.2f}%")

print("\n--- VERIFIED REASON EXAMPLES ---")

columns = [
    "product_id",
    "component_id",
    "supplier",
    "supplier_price_effect_per_unit",
    "supplier_reason"
]

print(
    verified[columns].head(20).to_string(index=False)
)

print("\n--- GENERATED REPORT ---")
print("[OK] supplier_reason_evidence.csv")
print("=" * 65)
