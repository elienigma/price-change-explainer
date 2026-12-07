
import re
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

COSTING_DATE = "2026-12-01"
BASELINE_DATE = "2025-12-31"


def normalize_name(value):
    if pd.isna(value):
        return ""

    name = str(value).upper()

    name = re.sub(
        r"\b(SDN|BHD|CO|LTD|LIMITED|INC|GMBH|JSC)\b",
        "",
        name
    )

    return re.sub(r"[^A-Z0-9]", "", name)



VENDOR_ALIASES = {
    "SHENZHENBRIGHTWAY": "100010",
    "DONGGUANHENGTAI": "100011",
    "NINGBOSUNRISE": "100012",
    "GUANGZHOUPEARL": "100013",
    "HAMBURGPRAEZISION": "100014",
    "STUTTGARTTECHNIK": "100015",
    "TEXASPOLYMER": "100016",
    "TAIPEITHERMAL": "100017",
    "HOCHI": "100018",
    "SEOULMICRO": "100019"
}


def resolve_vendor(name, vendors):
    normalized = normalize_name(name)

    if not normalized:
        return None

    matches = vendors[
        vendors["normalized_name"] == normalized
    ]

    if len(matches) == 1:
        return matches.iloc[0]["LIFNR"]

    alias_id = VENDOR_ALIASES.get(normalized)

    if alias_id is not None:
        if alias_id in vendors["LIFNR"].values:
            return alias_id

    return None



def load_csv(folder, filename):
    return pd.read_csv(
        folder / filename,
        dtype=str
    )


def main():
    print("=" * 60)
    print("RANDICOR EPIC - SUPPLIER EVIDENCE MATCHING")
    print("=" * 60)

    components = load_csv(
        OUTPUT_DIR, "component_comparison.csv"
    )

    suppliers = load_csv(
        DATA_DIR, "supplier_prices_clean.csv"
    )

    vendors = load_csv(
        DATA_DIR, "vendors_clean.csv"
    )

    prices = load_csv(
        DATA_DIR, "price_conditions_clean.csv"
    )

    vendors["normalized_name"] = (
        vendors["NAME1"].map(normalize_name)
    )

    suppliers["vendor_id"] = suppliers[
        "supplier"
    ].map(lambda name: resolve_vendor(name, vendors))

    components["historical_vendor_id"] = components[
        "supplier"
    ].map(lambda name: resolve_vendor(name, vendors))

    print("\n--- SUPPLIER IDENTITY MATCHING ---")

    print(f"Supplier records: {len(suppliers)}")

    print(
        "Resolved supplier records:",
        suppliers["vendor_id"].notna().sum()
    )

    print(
        "Unresolved supplier records:",
        suppliers["vendor_id"].isna().sum()
    )

    unresolved = suppliers.loc[
        suppliers["vendor_id"].isna(),
        "supplier"
    ].drop_duplicates()

    if not unresolved.empty:
        print("\nUnresolved supplier names:")
        print(unresolved.to_string(index=False))

    # Exclude future and pending prices.
    pending = suppliers[
        "pending_reply"
    ].str.lower().eq("true")

    future = suppliers[
        "effective_date"
    ] > COSTING_DATE

    eligible = suppliers[
        ~pending
        & ~future
        & suppliers["new_price"].notna()
        & suppliers["vendor_id"].notna()
        & (suppliers["effective_date"] > BASELINE_DATE)
    ].copy()

    print("\n--- EVIDENCE FILTERING ---")
    print(f"Costing date: {COSTING_DATE}")
    print(f"Future records excluded: {future.sum()}")
    print(f"Pending replies excluded: {pending.sum()}")
    print(f"Eligible evidence records: {len(eligible)}")

    active_prices = prices[
        (prices["Valid from"] <= COSTING_DATE)
        & (prices["Valid to"] >= COSTING_DATE)
    ].copy()

    evidence_records = []

    for _, component in components.iterrows():

        material = component["component_id"]
        vendor = component["historical_vendor_id"]

        result = component.to_dict()

        result.update({
            "evidence_status": "NO_EVIDENCE",
            "evidence_reason": None,
            "evidence_supplier": None,
            "evidence_date": None,
            "evidence_currency": None,
            "evidence_new_price": None,
            "evidence_source_file": None,
            "evidence_source_sheet": None,
            "evidence_source_row": None,
            "sap_supplier_price": None,
            "sap_currency": None,
            "sap_price_per": None
        })

        if component["change_status"] == "UNCHANGED":
            result["evidence_status"] = "NO_CHANGE"

        elif pd.isna(vendor):
            result["evidence_status"] = "UNRESOLVED_VENDOR"

        else:
            sap_matches = active_prices[
                (active_prices["Material"] == material)
                & (active_prices["Vendor"] == vendor)
            ]

            candidates = eligible[
                (eligible["material_id"] == material)
                & (eligible["vendor_id"] == vendor)
            ].sort_values(
                "effective_date",
                ascending=False
            )

            if len(sap_matches) != 1:
                result["evidence_status"] = (
                    "SAP_PRICE_NOT_UNIQUE"
                )

            else:
                sap = sap_matches.iloc[0]

                result["sap_supplier_price"] = sap["Net price"]
                result["sap_currency"] = sap["Crcy"]
                result["sap_price_per"] = sap["Per"]

                candidates = candidates[
                    (candidates["currency"] == sap["Crcy"])
                    & (
                        candidates["effective_date"]
                        == sap["Valid from"]
                    )
                ]

                if len(candidates) > 1:
                    result["evidence_status"] = (
                        "AMBIGUOUS_EVIDENCE"
                    )

                elif len(candidates) == 1:
                    row = candidates.iloc[0]

                    result.update({
                        "evidence_reason": row["reason"],
                        "evidence_supplier": row["supplier"],
                        "evidence_date": row["effective_date"],
                        "evidence_currency": row["currency"],
                        "evidence_new_price": row["new_price"],
                        "evidence_source_file": row["source_file"],
                        "evidence_source_sheet": row["source_sheet"],
                        "evidence_source_row": row["source_row"]
                    })

                    if pd.isna(row["reason"]):
                        result["evidence_status"] = (
                            "REASON_MISSING"
                        )
                    else:
                        result["evidence_status"] = (
                            "CANDIDATE_EVIDENCE"
                        )

        evidence_records.append(result)

    evidence = pd.DataFrame(evidence_records)

    evidence.to_csv(
        OUTPUT_DIR / "component_evidence.csv",
        index=False
    )

    suppliers.to_csv(
        OUTPUT_DIR / "supplier_identity_mapping.csv",
        index=False
    )

    print("\n--- EVIDENCE MATCHING RESULTS ---")
    print(evidence["evidence_status"].value_counts())

    print("\n--- SAMPLE MATCHED EVIDENCE ---")

    matched = evidence[
        evidence["evidence_status"]
        == "CANDIDATE_EVIDENCE"
    ]

    print(matched[[
        "product_id",
        "component_id",
        "cost_difference_myr",
        "evidence_supplier",
        "evidence_reason"
    ]].head(10).to_string(index=False))

    print("\n--- GENERATED REPORTS ---")
    print("[OK] component_evidence.csv")
    print("[OK] supplier_identity_mapping.csv")

    print("\n" + "=" * 60)
    print("Initial evidence matching completed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
