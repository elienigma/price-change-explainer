
import math
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

COSTING_DATE = "2026-12-01"
TOLERANCE = 0.0001


def load_csv(folder, filename):
    return pd.read_csv(folder / filename, dtype=str)


def number(value):
    try:
        value = float(value)
        return value if math.isfinite(value) else None
    except (ValueError, TypeError):
        return None


def close(a, b):
    if a is None or b is None:
        return False

    return abs(a - b) <= TOLERANCE


def get_fx(currency, fx):

    if currency == "MYR":
        return 1.0

    rows = fx[
        (fx["KURST"] == "M")
        & (fx["FCURR"] == currency)
        & (fx["TCURR"] == "MYR")
        & (fx["GDATU"] <= COSTING_DATE)
    ].sort_values("GDATU", ascending=False)

    if rows.empty:
        return None

    row = rows.iloc[0]

    rate = number(row["UKURS"])
    source_factor = number(row["FFACT"])
    target_factor = number(row["TFACT"])

    if (
        rate is None or rate <= 0
        or not source_factor
        or not target_factor
    ):
        return None

    return rate * target_factor / source_factor


def main():

    print("=" * 60)
    print("RANDICOR EPIC - PRICE AND FX RECONCILIATION")
    print("=" * 60)

    evidence = load_csv(
        OUTPUT_DIR, "component_evidence.csv"
    )

    suppliers = load_csv(
        DATA_DIR, "supplier_prices_clean.csv"
    )

    prices = load_csv(
        DATA_DIR, "price_conditions_clean.csv"
    )

    fx = load_csv(
        DATA_DIR, "exchange_rates_clean.csv"
    )

    active = prices[
        (prices["Valid from"] <= COSTING_DATE)
        & (prices["Valid to"] >= COSTING_DATE)
    ]

    records = []

    for _, component in evidence.iterrows():

        result = component.to_dict()

        result.update({
            "reconciliation_status": "NOT_RECONCILED",
            "current_vendor_id": None,
            "current_currency": None,
            "current_fx_rate": None,
            "historical_implied_fx": None,
            "current_normalized_price": None,
            "calculated_current_unit_myr": None,
            "unit_cost_residual_myr": None,
            "supplier_price_effect_myr": None,
            "fx_effect_myr": None,
            "decomposition_residual_myr": None,
            "evidence_verification": "NOT_VERIFIED"
        })

        material = component["component_id"]
        current_cost = number(
            component["current_unit_cost_myr"]
        )

        candidates = active[
            (active["Material"] == material)
            & (active["UoM"] == component["uom"])
        ]

        matches = []

        # Find SAP conditions reproducing the BOM cost.
        for _, sap in candidates.iterrows():

            price = number(sap["Net price"])
            per = number(sap["Per"])
            rate = get_fx(sap["Crcy"], fx)

            if (
                price is None or price < 0
                or not per or per < 0
                or rate is None
            ):
                continue

            normalized = price / per
            calculated = normalized * rate

            if close(calculated, current_cost):
                matches.append(
                    (sap, normalized, rate, calculated)
                )

        if len(matches) == 0:
            result["reconciliation_status"] = (
                "NO_COST_MATCH"
            )

        elif len(matches) > 1:
            result["reconciliation_status"] = (
                "AMBIGUOUS_COST_MATCH"
            )

        else:
            sap, normalized, rate, calculated = matches[0]

            result.update({
                "reconciliation_status": "COST_MATCH",
                "current_vendor_id": sap["Vendor"],
                "current_currency": sap["Crcy"],
                "current_fx_rate": rate,
                "current_normalized_price": normalized,
                "calculated_current_unit_myr": calculated,
                "unit_cost_residual_myr":
                    current_cost - calculated
            })

            same_vendor = (
                sap["Vendor"]
                == component["historical_vendor_id"]
            )

            same_currency = (
                sap["Crcy"] == component["currency"]
            )

            old_price = number(
                component["supplier_price"]
            )

            old_per = number(component["price_per"])
            old_cost = number(
                component["old_unit_cost_myr"]
            )

            quantity = number(
                component["old_quantity"]
            )

            current_quantity = number(
                component["current_quantity"]
            )

            # Separate price and FX effects only
            # when supplier and currency are unchanged.
            if (
                same_vendor
                and same_currency
                and old_price is not None
                and old_price > 0
                and old_per is not None
                and old_per > 0
                and old_cost is not None
                and quantity is not None
                and quantity == current_quantity
            ):

                old_normalized = old_price / old_per

                implied_fx = old_cost / old_normalized

                price_effect = (
                    (normalized - old_normalized)
                    * implied_fx
                    * quantity
                )

                fx_effect = (
                    normalized
                    * (rate - implied_fx)
                    * quantity
                )

                actual_difference = number(
                    component["cost_difference_myr"]
                )

                result.update({
                    "historical_implied_fx": implied_fx,
                    "supplier_price_effect_myr":
                        price_effect,
                    "fx_effect_myr": fx_effect,
                    "decomposition_residual_myr":
                        actual_difference
                        - price_effect
                        - fx_effect
                })

            # Verify the exact source evidence row.
            if component["evidence_status"] in [
                "CANDIDATE_EVIDENCE",
                "REASON_MISSING"
            ]:

                source = suppliers[
                    (
                        suppliers["source_file"]
                        == component["evidence_source_file"]
                    )
                    & (
                        suppliers["source_sheet"]
                        == component["evidence_source_sheet"]
                    )
                    & (
                        suppliers["source_row"]
                        == component["evidence_source_row"]
                    )
                ]

                if not same_vendor:
                    result["evidence_verification"] = (
                        "VENDOR_MISMATCH"
                    )

                elif len(source) != 1:
                    result["evidence_verification"] = (
                        "SOURCE_NOT_UNIQUE"
                    )

                else:
                    row = source.iloc[0]

                    quoted = number(row["new_price"])
                    quoted_per = number(row["price_per"])

                    if row["currency"] != sap["Crcy"]:
                        status = "CURRENCY_MISMATCH"

                    elif (
                        row["effective_date"]
                        != sap["Valid from"]
                    ):
                        status = "DATE_MISMATCH"

                    elif quoted is None:
                        status = "PRICE_MISSING"

                    elif quoted_per is None:
                        status = "PRICE_UNIT_UNKNOWN"

                    elif quoted_per <= 0:
                        status = "INVALID_PRICE_UNIT"

                    elif not close(
                        quoted / quoted_per,
                        normalized
                    ):
                        status = "PRICE_MISMATCH"

                    elif pd.isna(row["reason"]):
                        status = "REASON_MISSING"

                    else:
                        status = "PRICE_VERIFIED_REASON_PRESENT"

                    result["evidence_verification"] = status

        records.append(result)

    report = pd.DataFrame(records)

    report.to_csv(
        OUTPUT_DIR / "reconciled_evidence.csv",
        index=False
    )

    print("\n--- CURRENT BOM COST MATCHING ---")
    print(report[
        "reconciliation_status"
    ].value_counts().to_string())

    print("\n--- SUPPLIER EVIDENCE VERIFICATION ---")
    print(report[
        "evidence_verification"
    ].value_counts().to_string())

    print("\n--- CURRENT FX RATES ---")

    for currency in ["MYR", "CNY", "EUR", "USD"]:
        print(
            f"{currency}: {get_fx(currency, fx)}"
        )

    decomposed = report[
        report["fx_effect_myr"].notna()
    ]

    print("\n--- PRICE AND FX DECOMPOSITION ---")
    print(f"Total components: {len(report)}")
    print(f"Decomposed components: {len(decomposed)}")

    if not decomposed.empty:
        print(
            "Maximum decomposition residual:",
            decomposed[
                "decomposition_residual_myr"
            ].abs().max()
        )

    print("\n--- SAMPLE RECONCILED COMPONENTS ---")

    print(report[[
        "product_id",
        "component_id",
        "reconciliation_status",
        "supplier_price_effect_myr",
        "fx_effect_myr",
        "evidence_verification"
    ]].head(12).to_string(index=False))

    print("\n[OK] reconciled_evidence.csv")
    print("=" * 60)
    print("Initial reconciliation completed.")
    print("=" * 60)


if __name__ == "__main__":
    main()
