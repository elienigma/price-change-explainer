
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

report = pd.read_csv(
    OUTPUT_DIR / "supplier_reason_evidence.csv",
    dtype=str
)

evidence = pd.read_csv(
    OUTPUT_DIR / "supplier_identity_mapping.csv",
    dtype=str
)

unknown = report[
    report["reason_status"] == "PRICE_UNIT_UNKNOWN"
]

records = []

for _, supplier in unknown.iterrows():

    candidates = evidence[
        (
            evidence["source_file"]
            == supplier["reason_source_file"]
        )
        & (
            evidence["source_sheet"]
            == supplier["reason_source_sheet"]
        )
        & (
            evidence["source_row"]
            == supplier["reason_source_row"]
        )
    ]

    if len(candidates) != 1:
        continue

    row = candidates.iloc[0]

    quoted_price = float(row["new_price"])

    sap_price = float(
        supplier["current_supplier_price"]
    )

    sap_per = float(
        supplier["current_price_per"]
    )

    sap_normalized = float(
        supplier["current_normalized_price"]
    )

    difference = abs(quoted_price - sap_price)

    compatible = difference <= 0.0050000001

    possible_units = []

    for per in [1, 100, 1000]:

        normalized = quoted_price / per

        tolerance = 0.005 / sap_per + 1e-10

        if abs(normalized - sap_normalized) <= tolerance:
            possible_units.append(per)

    records.append({
        "product_id": supplier["product_id"],
        "component_id": supplier["component_id"],
        "vendor_id": supplier["vendor_id"],
        "supplier": supplier["supplier"],
        "source_format": row["source_format"],
        "quoted_price": quoted_price,
        "sap_price": sap_price,
        "sap_price_per": sap_per,
        "raw_price_difference": difference,
        "raw_price_compatible": compatible,
        "possible_price_units": ", ".join(
            str(x) for x in possible_units
        ),
        "possible_unit_count": len(possible_units),
        "reason": row["reason"],
        "source_file": row["source_file"],
        "source_sheet": row["source_sheet"],
        "source_row": row["source_row"]
    })

result = pd.DataFrame(records)

result.to_csv(
    OUTPUT_DIR / "unknown_price_unit_diagnostics.csv",
    index=False
)

print("=" * 65)
print("RANDICOR EPIC - PRICE UNIT DIAGNOSTICS")
print("=" * 65)

print("\n--- UNKNOWN PRICE UNIT RECORDS ---")
print(f"Total unknown records: {len(unknown)}")
print(f"Records inspected: {len(result)}")

print("\n--- SOURCE FORMATS ---")
print(result["source_format"].value_counts())

print("\n--- CORRESPONDING SAP PRICE UNITS ---")
print(result["sap_price_per"].value_counts())

print("\n--- RAW PRICE COMPATIBILITY ---")
print(result["raw_price_compatible"].value_counts())

print("\n--- POSSIBLE PRICE UNITS ---")
print(result["possible_price_units"].value_counts())

print("\n--- UNIT INFERENCE CANDIDATES ---")
print(result["possible_unit_count"].value_counts())

print("\n--- AVAILABLE SUPPLIER REASONS ---")
print(f"Reasons present: {result['reason'].notna().sum()}")
print(f"Reasons missing: {result['reason'].isna().sum()}")

print("\n--- SAMPLE RECORDS ---")

columns = [
    "component_id",
    "source_format",
    "quoted_price",
    "sap_price",
    "sap_price_per",
    "possible_price_units",
    "reason"
]

print(
    result[columns].head(20).to_string(index=False)
)

print("\n[OK] unknown_price_unit_diagnostics.csv")
print("=" * 65)
