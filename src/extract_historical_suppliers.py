
import re
import pandas as pd
from pathlib import Path
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "company_files"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

records = []
fx_records = []
issues = []

files = sorted(
    RAW_DIR.rglob("OldBOM_FY2025_*.xlsx")
)

for file in files:

    match = re.search(
        r"OldBOM_FY2025_(\d+)_",
        file.name
    )

    if not match:
        continue

    product_id = match.group(1)

    workbook = load_workbook(
        file,
        data_only=True,
        read_only=True
    )

    costing = workbook["Costing FY2025"]
    fx_sheet = workbook["FX Rates"]

    rates = {"MYR": 1.0}

    for row in fx_sheet.iter_rows(
        min_row=3,
        values_only=True
    ):
        if row[0] and isinstance(row[1], (int, float)):

            currency = str(row[0]).strip().upper()
            rate = float(row[1])

            rates[currency] = rate

            fx_records.append({
                "product_id": product_id,
                "currency": currency,
                "fx_rate": rate,
                "valid_from": row[2],
                "source_file": file.name
            })

    component_id = None
    description = None
    quantity = None
    uom = None
    old_average_cost = None

    for row_number, row in enumerate(
        costing.iter_rows(
            min_row=8,
            values_only=True
        ),
        start=8
    ):

        if len(row) < 13:
            continue

        part = str(row[1]).strip()

        if part.isdigit() and part.startswith("100"):

            component_id = part
            description = row[2]
            quantity = row[3]
            uom = row[4]
            old_average_cost = row[11]

        elif any(value is not None for value in row[:5]):

            component_id = None
            continue

        if component_id is None:
            continue

        supplier = row[5]
        currency = row[7]
        price = row[8]
        per = row[9]
        reported_myr = row[10]

        if not supplier:
            continue

        currency = str(currency).strip().upper()
        rate = rates.get(currency)

        if (
            not isinstance(price, (int, float))
            or not isinstance(per, (int, float))
            or per <= 0
            or rate is None
        ):
            issues.append({
                "source_file": file.name,
                "source_row": row_number,
                "component_id": component_id,
                "supplier": supplier,
                "issue": "INVALID_PRICE_OR_FX"
            })
            continue

        normalized_price = price / per
        calculated_myr = normalized_price * rate

        records.append({
            "product_id": product_id,
            "component_id": component_id,
            "description": description,
            "quantity": quantity,
            "uom": uom,
            "supplier": str(supplier).strip(),
            "origin": row[6],
            "currency": currency,
            "supplier_price": price,
            "price_per": per,
            "fx_rate": rate,
            "normalized_price": normalized_price,
            "reported_myr_per_unit": reported_myr,
            "calculated_myr_per_unit": calculated_myr,
            "old_average_unit_cost_myr": old_average_cost,
            "source_file": file.name,
            "source_sheet": "Costing FY2025",
            "source_row": row_number
        })

    workbook.close()

    print(f"[OK] {file.name}")

if not records:
    raise RuntimeError("No historical suppliers extracted.")

suppliers = pd.DataFrame(records)
historical_fx = pd.DataFrame(fx_records)

suppliers.to_csv(
    OUTPUT_DIR / "historical_suppliers_clean.csv",
    index=False
)

historical_fx.to_csv(
    OUTPUT_DIR / "historical_fx_clean.csv",
    index=False
)

pd.DataFrame(
    issues,
    columns=[
        "source_file",
        "source_row",
        "component_id",
        "supplier",
        "issue"
    ]
).to_csv(
    OUTPUT_DIR / "historical_extraction_issues.csv",
    index=False
)

counts = suppliers.groupby(
    ["product_id", "component_id"]
).size()

print("\n" + "=" * 60)
print("HISTORICAL SUPPLIER EXTRACTION")
print("=" * 60)

print(f"Workbooks processed: {len(files)}")
print(f"Products: {suppliers['product_id'].nunique()}")
print(f"BOM component records: {len(counts)}")
print(f"Supplier records: {len(suppliers)}")
print(f"Historical FX records: {len(historical_fx)}")
print(f"Extraction issues: {len(issues)}")

print("\n--- SUPPLIERS PER COMPONENT ---")
print(counts.value_counts().sort_index())

print("\n--- HISTORICAL FX RATES ---")
print(
    historical_fx[
        ["currency", "fx_rate"]
    ].drop_duplicates().to_string(index=False)
)

print("\n--- SAMPLE SUPPLIER RECORDS ---")

columns = [
    "product_id",
    "component_id",
    "supplier",
    "currency",
    "supplier_price",
    "price_per",
    "calculated_myr_per_unit"
]

print(
    suppliers[columns].head(15).to_string(index=False)
)

print("\n--- GENERATED FILES ---")
print("[OK] historical_suppliers_clean.csv")
print("[OK] historical_fx_clean.csv")
print("[OK] historical_extraction_issues.csv")
print("=" * 60)
