from pathlib import Path
from tempfile import NamedTemporaryFile
from .errors import checked


@checked
def load_to_csv(dataframe, filename="products.csv"):
    path = Path(filename)
    if dataframe.empty:
        raise ValueError("CSV kosong")
    with NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        stage = Path(tmp.name)
    try:
        dataframe.to_csv(stage, index=False, encoding="utf-8")
        stage.replace(path)
    finally:
        stage.unlink(missing_ok=True)
