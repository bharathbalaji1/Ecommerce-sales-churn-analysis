"""Download the UCI Online Retail dataset into data/ (not committed to git)."""
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = DATA_DIR / "online_retail.zip"
    if not zip_path.exists():
        print(f"Downloading {URL} ...")
        urllib.request.urlretrieve(URL, zip_path)
    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(DATA_DIR)
    print(f"Dataset ready in {DATA_DIR}")


if __name__ == "__main__":
    main()
