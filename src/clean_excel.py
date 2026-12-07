
import re
import pandas as pd
from pathlib import Path
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "company_files"
OUTPUT_DIR = BASE_DIR / "data" / "processed"


def clean_old_bom():
    records = []

    files = sorted(RAW_DIR.rglob("OldBOM_*.xlsx"))

    if len(files) != 12:
        raise ValueError(
            f"Expected 12 BOM files, found {len(files)}"
        )

    for file in files:
        workbook = load_workbook(file, data_only=True)
        sheet = workbook["Costing FY2025"]

        product_id = re.search(
            r"OldBOM_FY2025_(\d+)_", file.name
        ).group(1)

        count = 0

        for row_number, row in enumerate(
            sheet.iter_rows(values_only=True), start=1
        ):
            if len(row) < 13:
                continue

            component = str(row[1]).strip()

            if not component.isdigit():
                continue

            component = component.lstrip("0")

            if not component.startswith("100"):
                continue

            records.append({
                "product_id": product_id,
                "component_id": component,
                "description": row[2],
                "quantity": row[3],
                "uom": row[4],
                "supplier": row[5],
                "origin": row[6],
                "currency": row[7],
                "supplier_price": row[8],
                "price_per": row[9],
                "myr_per_unit": row[10],
                "old_unit_cost_myr": row[11],
                "old_extended_cost_myr": row[12],
                "source_file": file.name,
                "source_row": row_number
            })

            count += 1

        workbook.close()

        print(f"[OK] {file.name}: {count} records")

    df = pd.DataFrame(records)

    if df.empty:
        raise ValueError("No historical BOM records found.")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output = OUTPUT_DIR / "old_bom_clean.csv"

    df.to_csv(output, index=False)

    print("\n--- HISTORICAL BOM SUMMARY ---")
    print(f"Workbooks: {len(files)}")
    print(f"Products: {df['product_id'].nunique()}")
    print(f"Total records: {len(df)}")
    print(f"Duplicate rows: {df.duplicated().sum()}")
    print("\nMissing values by column:")
    print(df.isna().sum())
    print(f"\nSaved to: {output}")


if __name__ == "__main__":
    clean_old_bom()
