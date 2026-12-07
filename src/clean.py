
import csv
import pandas as pd
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw" / "exports"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def clean_id(value):
    return str(value).strip().lstrip("0") or "0"


def clean_number(value):
    value = str(value).strip()

    if not value:
        return None

    if value.endswith("-"):
        value = "-" + value[:-1]

    if "," in value:
        value = value.replace(".", "").replace(",", ".")

    return float(value)


def clean_date(value):
    return datetime.strptime(
        str(value).strip(), "%d.%m.%Y"
    ).date().isoformat()


def clean_sap_date(value):
    return datetime.strptime(
        str(value).strip(), "%Y%m%d"
    ).date().isoformat()


def clean_inverted_date(value):
    normal_date = str(99999999 - int(value)).zfill(8)
    return clean_sap_date(normal_date)


def read_sap_file(filename, delimiter, header_name):
    path = RAW_DIR / filename

    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = list(csv.reader(file, delimiter=delimiter))

    header_index = next(
        i for i, row in enumerate(rows)
        if row and row[0].strip() == header_name
    )

    headers = [value.strip() for value in rows[header_index]]
    records = []

    for row in rows[header_index + 1:]:
        if not row or not any(value.strip() for value in row):
            continue

        first = row[0].strip()

        if first == header_name or set(first) == {"-"}:
            continue

        if header_name == "KURST":
            valid = first == "M"
        else:
            valid = first.isdigit()

        if valid:
            if len(row) != len(headers):
                raise ValueError(f"Invalid row in {filename}: {row}")

            records.append([value.strip() for value in row])

    if not records:
        raise ValueError(f"No records found in {filename}")

    return pd.DataFrame(records, columns=headers)


def save_data(df, filename):
    path = OUTPUT_DIR / filename
    df.to_csv(path, index=False)

    print(f"[OK] {filename}: {len(df)} records")
    print(f"     Duplicate rows: {df.duplicated().sum()}")
    print(f"     Missing values: {df.isna().sum().sum()}")


def clean_bom():
    df = read_sap_file(
        "SAP_EXPORT_BOM.csv", ";", "Product"
    )

    df["Product"] = df["Product"].map(clean_id)
    df["Component"] = df["Component"].map(clean_id)
    df["Qty"] = df["Qty"].map(clean_number)
    df["Valid from"] = df["Valid from"].map(clean_date)

    save_data(df, "bom_clean.csv")


def clean_costed_bom():
    df = read_sap_file(
        "SAP_EXPORT_COSTED_BOM.csv", ";", "Product"
    )

    df["Product"] = df["Product"].map(clean_id)
    df["Component"] = df["Component"].map(clean_id)

    for column in ["Qty", "Unit cost", "Value"]:
        df[column] = df[column].map(clean_number)

    save_data(df, "costed_bom_clean.csv")



def clean_price_conditions():

    df = read_sap_file(
        "SAP_EXPORT_PRICE_CONDITIONS.csv",
        ";",
        "Vendor"
    )

    for column in ["Vendor", "Material"]:
        df[column] = df[column].map(clean_id)

    for column in ["Net price", "Chg %"]:
        df[column] = df[column].map(clean_number)

    df["Per"] = df["Per"].map(
        lambda x: clean_number(str(x).replace(".", ""))
    )

    for column in ["Valid from", "Valid to"]:
        df[column] = df[column].map(clean_date)

    save_data(df, "price_conditions_clean.csv")


def clean_vendors():
    df = read_sap_file(
        "SE16_LFA1.txt", "\t", "LIFNR"
    )

    df["LIFNR"] = df["LIFNR"].map(clean_id)

    save_data(df, "vendors_clean.csv")


def clean_materials():
    df = read_sap_file(
        "SE16_MARA.txt", "\t", "MATNR"
    )

    df["MATNR"] = df["MATNR"].map(clean_id)
    df["ERSDA"] = df["ERSDA"].map(clean_sap_date)

    save_data(df, "materials_clean.csv")


def clean_exchange_rates():
    df = read_sap_file(
        "SE16_TCURR.txt", "\t", "KURST"
    )

    df["GDATU"] = df["GDATU"].map(clean_inverted_date)

    for column in ["UKURS", "FFACT", "TFACT"]:
        df[column] = df[column].map(clean_number)

    save_data(df, "exchange_rates_clean.csv")


def main():
    print("=" * 50)
    print("RANDICOR EPIC - SAP DATA CLEANING")
    print("=" * 50)

    clean_bom()
    clean_costed_bom()
    clean_price_conditions()
    clean_vendors()
    clean_materials()
    clean_exchange_rates()

    print("=" * 50)
    print("SAP data cleaning completed.")
    print(f"Output folder: {OUTPUT_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    main()
