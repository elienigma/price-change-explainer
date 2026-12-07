
import numpy as np
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def percentage_change(old, current):
    denominator = old.replace(0, np.nan)
    return ((current - old) / denominator) * 100


def load_data():
    old = pd.read_csv(
        DATA_DIR / "old_bom_clean.csv",
        dtype=str
    )

    current = pd.read_csv(
        DATA_DIR / "costed_bom_clean.csv",
        dtype=str
    )

    return old, current


def calculate_components(old, current):

    current = current.rename(columns={
        "Product": "product_id",
        "Component": "component_id",
        "Qty": "current_quantity",
        "Unit cost": "current_unit_cost_myr",
        "Value": "current_extended_cost_myr"
    })

    current = current[[
        "product_id",
        "component_id",
        "current_quantity",
        "current_unit_cost_myr",
        "current_extended_cost_myr"
    ]]

    old = old.rename(columns={
        "quantity": "old_quantity"
    })

    df = old.merge(
        current,
        on=["product_id", "component_id"],
        how="outer",
        validate="one_to_one",
        indicator=True
    )

    if not df["_merge"].eq("both").all():
        raise ValueError("Unmatched BOM records detected.")

    df = df.drop(columns="_merge")

    numeric_columns = [
        "old_quantity",
        "current_quantity",
        "old_unit_cost_myr",
        "current_unit_cost_myr",
        "old_extended_cost_myr",
        "current_extended_cost_myr"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="raise"
        )

    if not np.isfinite(df[numeric_columns]).all().all():
        raise ValueError("Invalid numeric cost values.")

    df["unit_cost_difference_myr"] = (
        df["current_unit_cost_myr"]
        - df["old_unit_cost_myr"]
    )

    df["quantity_difference"] = (
        df["current_quantity"]
        - df["old_quantity"]
    )

    df["cost_difference_myr"] = (
        df["current_extended_cost_myr"]
        - df["old_extended_cost_myr"]
    )

    df["cost_change_pct"] = percentage_change(
        df["old_extended_cost_myr"],
        df["current_extended_cost_myr"]
    )

    # Separate unit price and quantity effects.
    df["price_effect_myr"] = (
        df["old_quantity"]
        * df["unit_cost_difference_myr"]
    )

    df["quantity_effect_myr"] = (
        df["quantity_difference"]
        * df["current_unit_cost_myr"]
    )

    # Preserve any difference caused by rounding
    # or source costing inconsistencies.
    df["reconciliation_residual_myr"] = (
        df["cost_difference_myr"]
        - df["price_effect_myr"]
        - df["quantity_effect_myr"]
    )

    df["old_cost_check_myr"] = (
        df["old_extended_cost_myr"]
        - df["old_quantity"]
        * df["old_unit_cost_myr"]
    )

    df["current_cost_check_myr"] = (
        df["current_extended_cost_myr"]
        - df["current_quantity"]
        * df["current_unit_cost_myr"]
    )

    df["change_status"] = np.select(
        [
            df["cost_difference_myr"] > 0.000001,
            df["cost_difference_myr"] < -0.000001
        ],
        ["INCREASE", "DECREASE"],
        default="UNCHANGED"
    )

    df["absolute_impact_myr"] = (
        df["cost_difference_myr"].abs()
    )

    return df.sort_values(
        ["product_id", "absolute_impact_myr"],
        ascending=[True, False]
    )


def calculate_products(components):

    summary = components.groupby(
        "product_id", as_index=False
    ).agg(
        component_count=("component_id", "count"),
        old_total_myr=("old_extended_cost_myr", "sum"),
        current_total_myr=(
            "current_extended_cost_myr", "sum"
        ),
        price_effect_myr=("price_effect_myr", "sum"),
        quantity_effect_myr=("quantity_effect_myr", "sum"),
        reconciliation_residual_myr=(
            "reconciliation_residual_myr", "sum"
        )
    )

    summary["cost_difference_myr"] = (
        summary["current_total_myr"]
        - summary["old_total_myr"]
    )

    summary["cost_change_pct"] = percentage_change(
        summary["old_total_myr"],
        summary["current_total_myr"]
    )

    summary["change_status"] = np.select(
        [
            summary["cost_difference_myr"] > 0.000001,
            summary["cost_difference_myr"] < -0.000001
        ],
        ["INCREASE", "DECREASE"],
        default="UNCHANGED"
    )

    return summary.sort_values(
        "cost_difference_myr",
        ascending=False
    )


def main():

    print("=" * 60)
    print("RANDICOR EPIC - BOM COST CALCULATION")
    print("=" * 60)

    old, current = load_data()

    components = calculate_components(old, current)
    products = calculate_products(components)

    top_drivers = components.groupby(
        "product_id", sort=False
    ).head(5)

    components.to_csv(
        OUTPUT_DIR / "component_comparison.csv",
        index=False,
        float_format="%.8f"
    )

    products.to_csv(
        OUTPUT_DIR / "product_cost_summary.csv",
        index=False,
        float_format="%.8f"
    )

    top_drivers.to_csv(
        OUTPUT_DIR / "top_cost_drivers.csv",
        index=False,
        float_format="%.8f"
    )

    print("\n--- CALCULATION SUMMARY ---")
    print(f"Products calculated: {len(products)}")
    print(f"Components calculated: {len(components)}")

    print("\n--- PRODUCT COST COMPARISON ---")

    columns = [
        "product_id",
        "old_total_myr",
        "current_total_myr",
        "cost_difference_myr",
        "cost_change_pct",
        "change_status"
    ]

    print(products[columns].to_string(
        index=False,
        float_format=lambda x: f"{x:.4f}"
    ))

    print("\n--- PRODUCT PRICE MOVEMENTS ---")
    print(products["change_status"].value_counts())

    print("\n--- COMPONENT PRICE MOVEMENTS ---")
    print(components["change_status"].value_counts())

    print("\n--- COST RECONCILIATION ---")

    print(
        "Maximum historical cost discrepancy:",
        components["old_cost_check_myr"].abs().max()
    )

    print(
        "Maximum current cost discrepancy:",
        components["current_cost_check_myr"].abs().max()
    )

    print(
        "Maximum reconciliation residual:",
        components[
            "reconciliation_residual_myr"
        ].abs().max()
    )

    print(
        "Components with changed quantities:",
        components["quantity_difference"].ne(0).sum()
    )

    print("\n--- GENERATED REPORTS ---")

    for filename in [
        "component_comparison.csv",
        "product_cost_summary.csv",
        "top_cost_drivers.csv"
    ]:
        print(f"[OK] {filename}")

    print("\n" + "=" * 60)
    print("BOM cost calculation completed.")
    print(f"Output folder: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()
