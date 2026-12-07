
import re
import pandas as pd
from pathlib import Path
from datetime import datetime, date
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "company_files"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

FORMATS = {
    "A": {
        "date": "Date",
        "supplier": "Supplier",
        "currency": "Cur",
        "price": "Price",
        "reason": "Why"
    },
    "B": {
        "date": "Eff. Date",
        "supplier": "Supplier Name",
        "currency": "CCY",
        "price": "Unit Price",
        "per": "UOM Qty",
        "reason": "Supplier remarks"
    },
    "C": {
        "date": "Effective",
        "supplier": "Supplier",
        "currency": "Cur",
        "price": "New Price",
        "old_price": "Old Price",
        "per": "Per",
        "reason": "Reason (supplier)"
    },
    "D": {
        "date": "Date",
        "supplier": "Vendor",
        "currency": "Curr",
        "price": "After",
        "old_price": "Before",
        "reason": "Remarks"
    }
}


def clean_text(value):
    if value is None:
        return None

    return str(value).strip() or None


def clean_price(value):
    if value is None:
        return None

    if isinstance(value, (int, float)):
        return float(value)

    value = str(value).strip()
    value = re.sub(r"[A-Za-z\s]", "", value)

    if not value:
        return None

    if "," in value and "." not in value:
        value = value.replace(",", ".")
    else:
        value = value.replace(",", "")

    return float(value)


def clean_date(value):
    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d")

    if value is None:
        return None

    value = str(value).strip()

    for fmt in [
        "%d/%m/%Y",
        "%d-%b-%y",
        "%d-%b-%Y",
        "%Y-%m-%d",
        "%d.%m.%Y",
        "%d/%m/%y"
    ]:
        try:
            return datetime.strptime(
                value, fmt
            ).strftime("%Y-%m-%d")
        except ValueError:
            continue

    return None


def detect_format(sheet):
    for row in sheet.iter_rows():
        headers = {
            str(cell.value).strip(): i
            for i, cell in enumerate(row)
            if cell.value is not None
        }

        for name, mapping in FORMATS.items():
            if all(
                header in headers
                for header in mapping.values()
            ):
                return row[0].row, name, headers

    raise ValueError("Unknown supplier table format")


def is_yellow(cell):
    fill = cell.fill

    return (
        fill.patternType == "solid"
        and fill.fgColor.type == "rgb"
        and str(fill.fgColor.rgb)[-6:].upper()
        in {"FFF2CC", "FFFF00"}
    )


def process_workbook(file):
    workbook = load_workbook(file, data_only=True)
    sheet = workbook.active

    material_id = re.search(
        r"PriceList_(\d+)_", file.name
    ).group(1)

    header_row, layout, headers = detect_format(sheet)
    mapping = FORMATS[layout]

    records = []
    previous_supplier = None

    for row in sheet.iter_rows(
        min_row=header_row + 1
    ):
        def get(field):
            if field not in mapping:
                return None

            return row[
                headers[mapping[field]]
            ].value

        effective_date = clean_date(get("date"))

        if effective_date is None:
            continue

        supplier = clean_text(get("supplier"))

        if supplier:
            previous_supplier = supplier
        elif layout == "C":
            supplier = previous_supplier

        price = clean_price(get("price"))
        old_price = clean_price(get("old_price"))

        currency = clean_text(get("currency"))
        reason = clean_text(get("reason"))

        price_per = clean_price(get("per"))

        pending_reply = any(
            is_yellow(cell) for cell in row
        )

        records.append({
            "material_id": material_id,
            "supplier": supplier,
            "effective_date": effective_date,
            "currency": currency,
            "old_price": old_price,
            "new_price": price,
            "price_per": price_per,
            "reason": reason,
            "pending_reply": pending_reply,
            "source_file": file.name,
            "source_sheet": sheet.title,
            "source_row": row[0].row,
            "source_format": layout
        })

    workbook.close()

    return records, layout


def main():
    files = sorted(
        RAW_DIR.rglob("PriceList_*.xlsx")
    )

    if len(files) != 49:
        raise ValueError(
            f"Expected 49 files, found {len(files)}"
        )

    all_records = []

    print("=" * 50)
    print("RANDICOR EPIC - SUPPLIER DATA CLEANING")
    print("=" * 50)

    for file in files:
        records, layout = process_workbook(file)

        all_records.extend(records)

        print(
            f"[OK] {file.name}: "
            f"{len(records)} records "
            f"(Format {layout})"
        )

    df = pd.DataFrame(all_records)

    if df.empty:
        raise ValueError("No supplier records found.")

    df = df.sort_values([
        "material_id",
        "supplier",
        "effective_date"
    ])

    OUTPUT_DIR.mkdir(
        parents=True, exist_ok=True
    )

    output = OUTPUT_DIR / "supplier_prices_clean.csv"

    df.to_csv(output, index=False)

    print("\n--- SUPPLIER CLEANING SUMMARY ---")
    print(f"Workbooks: {len(files)}")
    print(f"Materials: {df['material_id'].nunique()}")
    print(f"Total records: {len(df)}")
    print(f"Duplicate rows: {df.duplicated().sum()}")
    print(f"Pending replies: {df['pending_reply'].sum()}")

    print("\nRecords by format:")
    print(df["source_format"].value_counts())

    print("\nMissing values by column:")
    print(df.isna().sum())

    print(f"\nSaved to: {output}")


if __name__ == "__main__":
    main()
