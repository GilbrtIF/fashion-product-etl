import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

import main
from utils import extract
from utils.load import load_to_csv
from utils.load_postgres import load_to_postgres
from utils.load_sheets import load_to_sheets
from utils.transform import transform_data

ITEM = {
    "Title": "Dress",
    "Price": "$10.12",
    "Rating": "4 / 5",
    "Colors": "3 Colors",
    "Size": "Size: M",
    "Gender": "Gender: Women",
    "timestamp": "2026-03-01T10:00:00Z",
}


@pytest.mark.parametrize(
    "field,value",
    [
        ("Title", None),
        ("Gender", None),
        ("Size", None),
        ("Size", "Size: "),
        ("Price", "$0"),
        ("Rating", "7 / 5"),
        ("Rating", "4 / 10"),
        ("timestamp", "invalid"),
        ("Colors", "-1 Colors"),
    ],
)
def test_reject_bad_fields(field, value):
    assert transform_data([{**ITEM, field: value}]).empty


def test_timestamp_not_part_of_product_identity():
    df = transform_data(
        [
            ITEM,
            dict(ITEM, timestamp="2026-03-02T00:00:00Z"),
        ]
    )

    assert len(df) == 1
    assert df.iloc[0].timestamp == ITEM["timestamp"]
    assert df.iloc[0].Price == 161920


def test_partial_page():
    with patch.object(
        extract,
        "scrape_fashion_data",
        return_value=[ITEM],
    ):
        with pytest.raises(RuntimeError) as exc:
            extract.scrape_all_fashion_data()

        assert "1/20" in str(exc.value.__cause__)


def test_failed_csv_preserves_existing_file(tmp_path):
    path = tmp_path / "products.csv"
    path.write_text("old")

    with patch.object(
        pd.DataFrame,
        "to_csv",
        side_effect=PermissionError,
    ):
        with pytest.raises(RuntimeError):
            load_to_csv(
                transform_data([ITEM]),
                path,
            )

    assert path.read_text() == "old"
    assert list(tmp_path.iterdir()) == [path]


def test_sheets_replaces_stale_rows(monkeypatch):
    monkeypatch.delenv(
        "ETL_SHEETS_AUTH",
        raising=False,
    )

    with patch("utils.load_sheets.gspread.service_account") as auth:
        sheet = auth.return_value.open_by_key.return_value.worksheet.return_value

        sheet.row_count = 1001
        sheet.col_count = 7
        sheet.get.side_effect = [
            [1, 2, 3],
            [1, 2],
        ]

        load_to_sheets(
            transform_data([ITEM]),
            "key",
            "mock.json",
        )

        args = sheet.update.call_args.kwargs

        assert args["raw"]
        assert args["range_name"] == "A1:G3"
        assert args["values"][1][1] == 161920
        assert args["values"][2] == [""] * 7


def test_postgres_counts():
    with patch("utils.load_postgres.psycopg.connect") as connect:
        cursor = connect.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value

        cursor.fetchone.side_effect = [
            (1,),
            (0,),
        ]

        load_to_postgres(
            transform_data([ITEM]),
            "mock",
        )

        assert cursor.executemany.called

        with pytest.raises(RuntimeError):
            load_to_postgres(
                transform_data([ITEM]),
                "mock",
            )


def test_all_targets(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "main.py",
            "--postgres",
            "--sheets",
        ],
    )

    monkeypatch.setenv("ETL_DSN", "mock")
    monkeypatch.setenv("SHEET_ID", "mock")
    monkeypatch.setenv(
        "GOOGLE_APPLICATION_CREDENTIALS",
        __file__,
    )

    monkeypatch.setattr(
        main,
        "scrape_all_fashion_data",
        lambda: [ITEM] * 1000,
    )

    pg = MagicMock()
    sheets = MagicMock()

    monkeypatch.setattr(
        main,
        "load_to_postgres",
        pg,
    )

    monkeypatch.setattr(
        main,
        "load_to_sheets",
        sheets,
    )

    main.main()

    assert pd.read_csv("products.csv").shape == (1, 7)

    pg.assert_called_once()
    sheets.assert_called_once()


def test_sheets_oauth(monkeypatch):
    monkeypatch.setenv(
        "ETL_SHEETS_AUTH",
        "oauth",
    )

    with patch("utils.load_sheets.gspread.oauth") as auth:
        sheet = auth.return_value.open_by_key.return_value.worksheet.return_value

        sheet.row_count = 1001
        sheet.col_count = 7

        sheet.get.side_effect = [
            [],
            [1, 2],
        ]

        load_to_sheets(
            transform_data([ITEM]),
            "mock-key",
            "mock-oauth.json",
        )

        auth.assert_called_once_with(
            scopes=["https://www.googleapis.com/auth/spreadsheets"],
            credentials_filename="mock-oauth.json",
            authorized_user_filename=Path("google-oauth-token.json"),
        )

        sheet.update.assert_called_once()

        args = sheet.update.call_args.kwargs

        assert args["range_name"] == "A1:G2"
        assert args["raw"] is True
        assert len(args["values"]) == 2
        assert args["values"][1][1] == 161920
