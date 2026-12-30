import os
from pathlib import Path

import gspread

from .errors import checked


@checked
def load_to_sheets(df, key, credentials):
    if df.empty or not key or not credentials:
        raise ValueError("Data atau konfigurasi Sheets kosong")

    if os.getenv("ETL_SHEETS_AUTH") == "oauth":
        client = gspread.oauth(
            scopes=["https://www.googleapis.com/auth/spreadsheets"],
            credentials_filename=credentials,
            authorized_user_filename=Path(credentials).with_name(
                "google-oauth-token.json"
            ),
        )
    else:
        client = gspread.service_account(filename=credentials)

    sheet = client.open_by_key(key).worksheet("Products")
    rows = [df.columns.tolist(), *df.values.tolist()]

    if len(rows) > sheet.row_count or sheet.col_count < 7:
        raise ValueError("Siapkan tab Products dengan minimal 1001 baris dan 7 kolom")

    # Overwrite stale rows in the same call without clearing the sheet upfront.
    old_count = len(sheet.get("A:G"))
    rows.extend([[""] * 7 for _ in range(old_count - len(rows))])

    sheet.update(
        range_name=f"A1:G{len(rows)}",
        values=rows,
        raw=True,
    )

    if len(sheet.get("A:G")) != len(df) + 1:
        raise ValueError("Jumlah baris Sheets berbeda")
