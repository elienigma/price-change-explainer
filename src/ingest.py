
from pathlib import Path
from openpyxl import load_workbook

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"


def inspect_data():
    print("=" * 50)
    print("RANDICOR EPIC - DATA INGESTION")
    print("=" * 50)

    if not RAW_DIR.exists():
        raise FileNotFoundError(RAW_DIR)

    csv_files = sorted(RAW_DIR.rglob("*.csv"))
    txt_files = sorted(RAW_DIR.rglob("*.txt"))
    excel_files = sorted(RAW_DIR.rglob("*.xlsx"))

    print(f"\nCSV files: {len(csv_files)}")
    print(f"TXT files: {len(txt_files)}")
    print(f"Excel files: {len(excel_files)}")

    print("\n--- SAP EXPORTS ---")

    for file in csv_files + txt_files:
        print(f"[FOUND] {file.name}")

    print("\n--- COMPANY EXCEL FILES ---")

    errors = []

    for file in excel_files:
        try:
            workbook = load_workbook(
                file,
                read_only=True,
                data_only=True
            )

            print(f"[OK] {file.name}")
            print(f"     Sheets: {workbook.sheetnames}")

            workbook.close()

        except Exception as error:
            errors.append(file.name)
            print(f"[ERROR] {file.name}: {error}")

    print("\n" + "=" * 50)
    print("INGESTION SUMMARY")
    print(f"Total files: {len(csv_files + txt_files + excel_files)}")
    print(f"Excel errors: {len(errors)}")

    if errors:
        raise RuntimeError("Some Excel files could not be opened.")

    print("Data inspection completed.")
    print("=" * 50)


if __name__ == "__main__":
    inspect_data()
