import pandas as pd

from utils.load import load_to_csv


def test_load_to_csv_creates_file(tmp_path):
    df = pd.DataFrame(
        [
            {
                "Title": "T-shirt 2",
                "Price": 1600000.0,
                "Rating": 4.5,
                "Colors": 3,
                "Size": "M",
                "Gender": "Men",
            }
        ]
    )

    output_file = tmp_path / "products.csv"
    load_to_csv(df, output_file)

    loaded_df = pd.read_csv(output_file)

    assert output_file.exists()
    assert len(loaded_df) == 1
    assert loaded_df.loc[0, "Title"] == "T-shirt 2"


def test_load_to_csv_preserves_columns(tmp_path):
    df = pd.DataFrame(
        [
            {
                "Title": "Jacket 1",
                "Price": 800000.0,
                "Rating": 4.0,
                "Colors": 2,
                "Size": "L",
                "Gender": "Women",
            }
        ]
    )

    output_file = tmp_path / "products.csv"
    load_to_csv(df, output_file)

    loaded_df = pd.read_csv(output_file)

    assert list(loaded_df.columns) == ["Title", "Price", "Rating", "Colors", "Size", "Gender"]