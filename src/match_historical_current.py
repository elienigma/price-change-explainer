
import pandas as pd
from pathlib import Path
from match_evidence import normalize_name, resolve_vendor
from reconcile import get_fx

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

COSTING_DATE = "2026-12-01"

historical = pd.read_csv(
    DATA_DIR / "historical_suppliers_clean.csv",
    dtype=str
)

vendors = pd.read_csv(
    DATA_DIR / "vendors_clean.csv",
    dtype=str
)

prices = pd.read_csv(
    DATA_DIR / "price_conditions_clean.csv",
    dtype=str
)

fx = pd.read_csv(
    DATA_DIR / "exchange_rates_clean.csv",
    dtype=str
)

vendors["normalized_name"] = vendors["NAME1"].map(
    normalize_name
)

historical["vendor_id"] = historical["supplier"].apply(
    lambda name: resolve_vendor(name, vendors)
)

active = prices[
    (prices["Valid from"] <= COSTING_DATE)
    & (prices["Valid to"] >= COSTING_DATE)
].copy()

records = []
component_records = []

for (product, material), old in historical.groupby(
    ["product_id", "component_id"]
):

    uom = old["uom"].iloc[0]

    current = active[
        (active["Material"] == material)
        & (active["UoM"] == uom)
    ]

    old_ids = set(old["vendor_id"].dropna())
    current_ids = set(current["Vendor"])

    matched = old_ids & current_ids
    removed = old_ids - current_ids
    added = current_ids - old_ids

    if old["vendor_id"].isna().any():
        status = "UNRESOLVED_VENDOR"

    elif old["vendor_id"].duplicated().any():
        status = "DUPLICATE_HISTORICAL_VENDOR"

    elif current["Vendor"].duplicated().any():
        status = "DUPLICATE_CURRENT_VENDOR"

    elif old_ids == current_ids:
        status = "SAME_SUPPLIERS"

    else:
        status = "SUPPLIER_MIX_CHANGED"

    component_records.append({
        "product_id": product,
        "component_id": material,
        "historical_supplier_count": len(old),
        "current_supplier_count": len(current),
        "matched_suppliers": len(matched),
        "removed_suppliers": len(removed),
        "added_suppliers": len(added),
        "unresolved_suppliers": int(
            old["vendor_id"].isna().sum()
        ),
        "supplier_mix_status": status
    })

    for _, previous in old.iterrows():

        result = previous.to_dict()
        result["matching_status"] = "NOT_MATCHED"

        vendor_id = previous["vendor_id"]

        if pd.isna(vendor_id):
            result["matching_status"] = (
                "UNRESOLVED_VENDOR"
            )

        else:

            candidates = current[
                current["Vendor"] == vendor_id
            ]

            if candidates.empty:
                result["matching_status"] = (
                    "SUPPLIER_REMOVED"
                )

            elif len(candidates) > 1:
                result["matching_status"] = (
                    "AMBIGUOUS_CURRENT_PRICE"
                )

            else:

                latest = candidates.iloc[0]

                current_price = float(
                    latest["Net price"]
                )

                current_per = float(latest["Per"])

                current_fx = get_fx(
                    latest["Crcy"], fx
                )

                result.update({
                    "current_supplier": latest["Vendor name"],
                    "current_currency": latest["Crcy"],
                    "current_supplier_price": current_price,
                    "current_price_per": current_per,
                    "current_fx_rate": current_fx,
                    "current_valid_from": latest["Valid from"],
                    "current_valid_to": latest["Valid to"]
                })

                if current_fx is None or current_per <= 0:
                    result["matching_status"] = (
                        "INVALID_CURRENT_PRICE_OR_FX"
                    )

                else:

                    normalized = current_price / current_per

                    result.update({
                        "current_normalized_price": normalized,
                        "current_myr_per_unit": (
                            normalized * current_fx
                        ),
                        "matching_status": (
                            "MATCHED"
                            if previous["currency"] == latest["Crcy"]
                            else "CURRENCY_CHANGED"
                        )
                    })

        records.append(result)

    for _, latest in current[
        current["Vendor"].isin(added)
    ].iterrows():

        current_fx = get_fx(latest["Crcy"], fx)
        current_price = float(latest["Net price"])
        current_per = float(latest["Per"])

        normalized = (
            current_price / current_per
            if current_per > 0 else None
        )

        records.append({
            "product_id": product,
            "component_id": material,
            "vendor_id": latest["Vendor"],
            "uom": uom,
            "current_supplier": latest["Vendor name"],
            "current_currency": latest["Crcy"],
            "current_supplier_price": current_price,
            "current_price_per": current_per,
            "current_fx_rate": current_fx,
            "current_normalized_price": normalized,
            "current_myr_per_unit": (
                normalized * current_fx
                if normalized is not None
                and current_fx is not None
                else None
            ),
            "current_valid_from": latest["Valid from"],
            "current_valid_to": latest["Valid to"],
            "matching_status": (
                "POSSIBLE_SUPPLIER_ADDED"
                if old["vendor_id"].isna().any()
                else "SUPPLIER_ADDED"
            )
        })

report = pd.DataFrame(records)
components = pd.DataFrame(component_records)

report.to_csv(
    OUTPUT_DIR / "historical_current_supplier_matching.csv",
    index=False
)

components.to_csv(
    OUTPUT_DIR / "supplier_mix_verification.csv",
    index=False
)

print("=" * 65)
print("RANDICOR EPIC - HISTORICAL CURRENT SUPPLIER MATCHING")
print("=" * 65)

print("\n--- HISTORICAL SUPPLIER IDENTITIES ---")
print(f"Historical records: {len(historical)}")
print(f"Resolved: {historical['vendor_id'].notna().sum()}")
print(f"Unresolved: {historical['vendor_id'].isna().sum()}")

print("\n--- SUPPLIER MATCHING RESULTS ---")
print(report["matching_status"].value_counts())

print("\n--- SUPPLIER MIX VERIFICATION ---")
print(components["supplier_mix_status"].value_counts())

print("\n--- TOTAL SUPPLIER COUNTS ---")
print(
    components[
        [
            "historical_supplier_count",
            "current_supplier_count",
            "matched_suppliers",
            "removed_suppliers",
            "added_suppliers"
        ]
    ].sum()
)

print("\n--- UNRESOLVED SUPPLIER NAMES ---")

unresolved = historical[
    historical["vendor_id"].isna()
]

if unresolved.empty:
    print("None")
else:
    print(
        unresolved["supplier"]
        .drop_duplicates()
        .to_string(index=False)
    )

print("\n--- SUPPLIER MIX EXCEPTIONS ---")

exceptions = components[
    components["supplier_mix_status"] != "SAME_SUPPLIERS"
]

if exceptions.empty:
    print("All components retain the same supplier identities.")
else:
    print(exceptions.to_string(index=False))

print("\n--- GENERATED REPORTS ---")
print("[OK] historical_current_supplier_matching.csv")
print("[OK] supplier_mix_verification.csv")
print("=" * 65)
