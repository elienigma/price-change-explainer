
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"


def load_data(filename):
    return pd.read_csv(
        DATA_DIR / filename,
        dtype=str
    )


def check(label, condition):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {label}")
    return bool(condition)


def main():
    print("=" * 50)
    print("RANDICOR EPIC - DATA VALIDATION")
    print("=" * 50)

    bom = load_data("bom_clean.csv")
    current = load_data("costed_bom_clean.csv")
    old = load_data("old_bom_clean.csv")
    prices = load_data("price_conditions_clean.csv")
    suppliers = load_data("supplier_prices_clean.csv")
    vendors = load_data("vendors_clean.csv")
    materials = load_data("materials_clean.csv")
    fx = load_data("exchange_rates_clean.csv")

    results = []

    print("\n--- DATASET COUNTS ---")

    datasets = {
        "BOM": bom,
        "Current BOM": current,
        "Historical BOM": old,
        "SAP prices": prices,
        "Supplier prices": suppliers,
        "Vendors": vendors,
        "Materials": materials,
        "Exchange rates": fx
    }

    for name, df in datasets.items():
        print(f"{name}: {len(df)} records")

    print("\n--- PRODUCT VALIDATION ---")

    old_products = set(old["product_id"])
    current_products = set(current["Product"])

    results.append(check(
        "12 historical products",
        len(old_products) == 12
    ))

    results.append(check(
        "Historical and current product IDs match",
        old_products == current_products
    ))

    print("\n--- COMPONENT VALIDATION ---")

    old_keys = set(zip(
        old["product_id"],
        old["component_id"]
    ))

    current_keys = set(zip(
        current["Product"],
        current["Component"]
    ))

    print(f"Historical unique keys: {len(old_keys)}")
    print(f"Current unique keys: {len(current_keys)}")
    print(f"Matched keys: {len(old_keys & current_keys)}")

    print(f"Historical only: {old_keys - current_keys}")
    print(f"Current only: {current_keys - old_keys}")

    results.append(check(
        "Historical and current component keys match",
        old_keys == current_keys
    ))

    results.append(check(
        "Historical BOM keys are unique",
        not old.duplicated(
            ["product_id", "component_id"]
        ).any()
    ))

    results.append(check(
        "Current BOM keys are unique",
        not current.duplicated(
            ["Product", "Component"]
        ).any()
    ))

    print("\n--- MATERIAL AND VENDOR VALIDATION ---")

    material_ids = set(materials["MATNR"])
    vendor_ids = set(vendors["LIFNR"])

    results.append(check(
        "All BOM products exist in material master",
        current_products <= material_ids
    ))

    results.append(check(
        "All BOM components exist in material master",
        set(current["Component"]) <= material_ids
    ))

    results.append(check(
        "All SAP price materials exist in material master",
        set(prices["Material"]) <= material_ids
    ))

    results.append(check(
        "All SAP price vendors exist in vendor master",
        set(prices["Vendor"]) <= vendor_ids
    ))

    results.append(check(
        "All supplier price materials exist in material master",
        set(suppliers["material_id"]) <= material_ids
    ))

    print("\n--- SUPPLIER COVERAGE ---")

    components = set(current["Component"])
    supplier_materials = set(suppliers["material_id"])

    covered = components & supplier_materials

    coverage = (
        len(covered) / len(components) * 100
        if components else 0
    )

    print(f"Unique BOM components: {len(components)}")
    print(f"Components with supplier history: {len(covered)}")
    print(f"Supplier coverage: {coverage:.2f}%")
    print(f"Uncovered components: {components - covered}")

    results.append(check(
        "All BOM components have supplier history",
        components <= supplier_materials
    ))

    print("\n--- MISSING SAP PRICE VALUES ---")

    print(prices.isna().sum().to_string())

    print("\n--- PENDING SUPPLIER REPLIES ---")

    pending = suppliers[
        suppliers["pending_reply"]
        .str.lower().eq("true")
    ]

    missing_price = suppliers[
        suppliers["new_price"].isna()
    ]

    print(f"Pending replies: {len(pending)}")
    print(f"Missing new prices: {len(missing_price)}")

    print(
        "Missing prices without pending flag:",
        len(missing_price[
            ~missing_price["pending_reply"]
            .str.lower().eq("true")
        ])
    )

    print("\nPending reply details:")

    print(pending[[
        "material_id",
        "supplier",
        "effective_date",
        "new_price",
        "reason"
    ]].to_string(index=False))

    print("\n--- COST FIELD VALIDATION ---")

    cost_fields = [
        (old, "quantity"),
        (old, "old_unit_cost_myr"),
        (old, "old_extended_cost_myr"),
        (current, "Qty"),
        (current, "Unit cost"),
        (current, "Value")
    ]

    for df, column in cost_fields:
        numeric = pd.to_numeric(
            df[column], errors="coerce"
        )

        results.append(check(
            f"{column}: valid non-negative numbers",
            numeric.notna().all()
            and (numeric >= 0).all()
            and (numeric < float("inf")).all()
        ))

    print("\n" + "=" * 50)
    print("VALIDATION SUMMARY")
    print(f"Checks performed: {len(results)}")
    print(f"Passed: {sum(results)}")
    print(f"Failed: {len(results) - sum(results)}")

    if all(results):
        print("Initial validation passed.")
    else:
        print("Review failed checks before calculation.")

    print("=" * 50)


if __name__ == "__main__":
    main()
