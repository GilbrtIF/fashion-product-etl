import argparse
import os
from pathlib import Path
from utils.extract import scrape_all_fashion_data
from utils.transform import transform_data
from utils.load import load_to_csv
from utils.load_postgres import load_to_postgres
from utils.load_sheets import load_to_sheets


def main():
    parser = argparse.ArgumentParser(description="Fashion Studio ETL")
    parser.add_argument("--postgres", action="store_true")
    parser.add_argument("--sheets", action="store_true")
    args = parser.parse_args()
    dsn = os.getenv("ETL_DSN")
    key = os.getenv("SHEET_ID")
    credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if args.postgres and not dsn:
        parser.error("Isi ETL_DSN")
    if args.sheets and not (key and credentials and Path(credentials).is_file()):
        parser.error("Periksa SHEET_ID dan GOOGLE_APPLICATION_CREDENTIALS")
    raw = scrape_all_fashion_data()
    df = transform_data(raw)
    print(f"Mentah: {len(raw)} | Bersih: {len(df)} | Dibuang: {len(raw)-len(df)}")
    if len(raw) != 1000 or df.empty or "timestamp" not in df:
        raise ValueError("Ekstraksi tidak lengkap atau tidak ada data valid")
    load_to_csv(df)
    print("CSV tersimpan")
    if args.postgres:
        load_to_postgres(df, dsn)
        print("PostgreSQL tersimpan")
    if args.sheets:
        load_to_sheets(df, key, credentials)
        print("Google Sheets tersimpan")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError) as exc:
        while exc.__cause__:
            print(str(exc))
            exc = exc.__cause__
        raise SystemExit(str(exc) if isinstance(exc, ValueError) else "Periksa koneksi dan izin tujuan.")
