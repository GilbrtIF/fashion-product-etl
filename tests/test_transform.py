from pandas.api.types import is_float_dtype, is_integer_dtype, is_object_dtype

from utils.transform import (
    transform_data,
    _convert_price_to_rupiah,
    _clean_rating,
)


def test_convert_price_to_rupiah_valid():
    assert _convert_price_to_rupiah("$100.00") == 1600000.0
    assert _convert_price_to_rupiah("$10.50") == 168000.0


def test_convert_price_to_rupiah_invalid():
    assert _convert_price_to_rupiah("Price Unavailable") is None
    assert _convert_price_to_rupiah(None) is None
    assert _convert_price_to_rupiah("invalid") is None


def test_clean_rating_valid():
    assert _clean_rating("4.5 / 5") == 4.5
    assert _clean_rating("3.9 / 5") == 3.9


def test_clean_rating_invalid():
    assert _clean_rating("Not Rated") is None
    assert _clean_rating("Invalid Rating / 5") is None
    assert _clean_rating(None) is None


def test_transform_data_cleans_invalid_duplicate_and_types():
    raw_data = [
        {
            "Title": "T-shirt 2",
            "Price": "$100.00",
            "Rating": "4.5 / 5",
            "Colors": "3 Colors",
            "Size": "Size: M",
            "Gender": "Gender: Men",
        },
        {
            "Title": "T-shirt 2",
            "Price": "$100.00",
            "Rating": "4.5 / 5",
            "Colors": "3 Colors",
            "Size": "Size: M",
            "Gender": "Gender: Men",
        },
        {
            "Title": "Unknown Product",
            "Price": "Price Unavailable",
            "Rating": "Not Rated",
            "Colors": "5 Colors",
            "Size": "Size: L",
            "Gender": "Gender: Women",
        },
    ]

    df = transform_data(raw_data)

    assert len(df) == 1
    assert df.iloc[0]["Title"] == "T-shirt 2"
    assert df.iloc[0]["Price"] == 1600000.0
    assert df.iloc[0]["Rating"] == 4.5
    assert df.iloc[0]["Colors"] == 3
    assert df.iloc[0]["Size"] == "M"
    assert df.iloc[0]["Gender"] == "Men"

    assert df.duplicated().sum() == 0
    assert "Unknown Product" not in df["Title"].values

    assert is_object_dtype(df["Title"])
    assert is_float_dtype(df["Price"])
    assert is_float_dtype(df["Rating"])
    assert is_integer_dtype(df["Colors"])
    assert is_object_dtype(df["Size"])
    assert is_object_dtype(df["Gender"])


def test_transform_data_removes_null_rows():
    raw_data = [
        {
            "Title": "Jacket 1",
            "Price": "$50.00",
            "Rating": "4.0 / 5",
            "Colors": "2 Colors",
            "Size": "Size: L",
            "Gender": "Gender: Women",
        },
        {
            "Title": "Hoodie 2",
            "Price": None,
            "Rating": "4.2 / 5",
            "Colors": "4 Colors",
            "Size": "Size: M",
            "Gender": "Gender: Men",
        },
    ]

    df = transform_data(raw_data)

    assert len(df) == 1
    assert df.iloc[0]["Title"] == "Jacket 1"


def test_transform_data_output_columns():
    raw_data = [
        {
            "Title": "Dress 1",
            "Price": "$80.00",
            "Rating": "4.1 / 5",
            "Colors": "2 Colors",
            "Size": "Size: S",
            "Gender": "Gender: Women",
        }
    ]

    df = transform_data(raw_data)

    assert list(df.columns) == ["Title", "Price", "Rating", "Colors", "Size", "Gender"]
    assert df.iloc[0]["Price"] == 1280000.0
    assert df.iloc[0]["Rating"] == 4.1
    assert df.iloc[0]["Colors"] == 2
    assert df.iloc[0]["Size"] == "S"
    assert df.iloc[0]["Gender"] == "Women"