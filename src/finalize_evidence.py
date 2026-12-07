
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"

report = pd.read_csv(
    OUTPUT_DIR / "supplier_reason_evidence.csv",
    dtype=str
)

diagnostics = pd.read_csv(
    OUTPUT_DIR / "unknown_price_unit_diagnostics.csv",
    dtype=str
)

keys = [
    "product_id",
    "component_id",
    "vendor_id"
]

if report.duplicated(keys).any():
    raise RuntimeError("Duplicate supplier evidence records.")

if diagnostics.duplicated(keys).any():
    raise RuntimeError("Duplicate diagnostic records.")

diagnostic_columns = keys + [
    "quoted_price",
    "sap_price_per",
    "raw_price_compatible",
    "possible_price_units",
    "possible_unit_count"
]

report = report.merge(
    diagnostics[diagnostic_columns],
    on=keys,
    how="left",
    validate="one_to_one"
)

report["final_evidence_status"] = report["reason_status"]
report["inferred_price_per"] = None
report["evidence_confidence"] = "UNVERIFIED"
report["usable_supplier_reason"] = None

for index, row in report.iterrows():

    status = row["reason_status"]

    reason_present = (
        pd.notna(row["supplier_reason"])
        and bool(str(row["supplier_reason"]).strip())
    )

    if status == "PRICE_VERIFIED_REASON_PRESENT":

        report.at[index, "evidence_confidence"] = "HIGH"

        report.at[index, "usable_supplier_reason"] = (
            row["supplier_reason"]
        )

    elif status == "NO_PRICE_CHANGE":

        report.at[index, "evidence_confidence"] = (
            "NOT_APPLICABLE"
        )

    elif status == "PRICE_UNIT_UNKNOWN":

        if pd.isna(row["possible_unit_count"]):

            report.at[index, "final_evidence_status"] = (
                "DIAGNOSTIC_MISSING"
            )

            continue

        count = int(float(row["possible_unit_count"]))

        if count == 0:

            report.at[index, "final_evidence_status"] = (
                "PRICE_MISMATCH"
            )

            continue

        if count != 1:

            report.at[index, "final_evidence_status"] = (
                "AMBIGUOUS_PRICE_UNIT"
            )

            continue

        inferred_per = float(
            row["possible_price_units"]
        )

        sap_per = float(row["sap_price_per"])

        raw_compatible = (
            str(row["raw_price_compatible"]).lower()
            == "true"
        )

        if inferred_per != sap_per or not raw_compatible:

            report.at[index, "final_evidence_status"] = (
                "PRICE_UNIT_INFERENCE_UNCERTAIN"
            )

            continue

        report.at[index, "inferred_price_per"] = (
            inferred_per
        )

        if reason_present:

            report.at[index, "final_evidence_status"] = (
                "INFERRED_UNIT_REASON_PRESENT"
            )

            report.at[index, "evidence_confidence"] = (
                "MEDIUM"
            )

            report.at[index, "usable_supplier_reason"] = (
                row["supplier_reason"]
            )

        else:

            report.at[index, "final_evidence_status"] = (
                "INFERRED_UNIT_REASON_MISSING"
            )

# Calculate evidence coverage.

changed = report[
    report["reason_status"] != "NO_PRICE_CHANGE"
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

unsupported = changed[
    changed["usable_supplier_reason"].isna()
]

coverage = (
    len(usable) / len(changed) * 100
    if len(changed) else 0
)

# Save the final evidence dataset.

report.to_csv(
    OUTPUT_DIR / "final_supplier_evidence.csv",
    index=False
)

unsupported.to_csv(
    OUTPUT_DIR / "supplier_evidence_exceptions.csv",
    index=False
)

print("=" * 65)
print("RANDICOR EPIC - FINAL EVIDENCE CLASSIFICATION")
print("=" * 65)

print("\n--- ANALYSIS COVERAGE ---")
print(f"Total supplier records: {len(report)}")
print(f"Supplier price changes: {len(changed)}")

print("\n--- FINAL EVIDENCE STATUS ---")
print(
    report["final_evidence_status"].value_counts()
)

print("\n--- EVIDENCE CONFIDENCE ---")
print(
    report["evidence_confidence"].value_counts()
)

print("\n--- USABLE REASON COVERAGE ---")
print(f"High confidence reasons: {len(high)}")
print(f"Medium confidence reasons: {len(medium)}")
print(f"Total usable reasons: {len(usable)}")
print(f"Unsupported reasons: {len(unsupported)}")
print(f"Usable reason coverage: {coverage:.2f}%")

print("\n--- COVERAGE BY PRODUCT ---")

for product, group in changed.groupby("product_id"):

    available = group["usable_supplier_reason"].notna().sum()

    percentage = available / len(group) * 100

    print(
        f"{product}: "
        f"{available}/{len(group)} "
        f"({percentage:.2f}%)"
    )

print("\n--- PRICE DISCREPANCIES ---")

mismatches = report[
    report["final_evidence_status"] == "PRICE_MISMATCH"
]

columns = [
    "product_id",
    "component_id",
    "supplier",
    "quoted_price",
    "current_supplier_price",
    "supplier_reason"
]

if mismatches.empty:
    print("None")
else:
    print(
        mismatches[columns].to_string(index=False)
    )

print("\n--- GENERATED REPORTS ---")
print("[OK] final_supplier_evidence.csv")
print("[OK] supplier_evidence_exceptions.csv")
print("=" * 65)
