"""Download the public Olist archive; user must review/accept source terms."""

from pathlib import Path
from urllib.request import urlretrieve
from zipfile import BadZipFile, ZipFile

URL = "https://www.kaggle.com/api/v1/datasets/download/olistbr/brazilian-ecommerce"
RAW = Path("data/raw")


def download() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    archive = RAW / "olist.zip"
    if not archive.exists():
        temporary = archive.with_suffix(".zip.part")
        print("Downloading Olist public dataset from Kaggle…")
        try:
            urlretrieve(URL, temporary)
            with ZipFile(temporary) as candidate:
                bad_member = candidate.testzip()
                if bad_member:
                    raise BadZipFile(f"Corrupt member in downloaded archive: {bad_member}")
            temporary.replace(archive)
        finally:
            temporary.unlink(missing_ok=True)
    root = RAW.resolve()
    with ZipFile(archive) as zf:
        for member in zf.infolist():
            destination = (RAW / member.filename).resolve()
            if not destination.is_relative_to(root):
                raise ValueError(f"Unsafe archive member path: {member.filename!r}")
        zf.extractall(RAW)
    required = [
        "olist_orders_dataset.csv",
        "olist_order_items_dataset.csv",
        "olist_customers_dataset.csv",
    ]
    missing = [name for name in required if not (RAW / name).exists()]
    if missing:
        raise FileNotFoundError(f"Archive missing required files: {missing}")
    print(f"Extracted files to {RAW}. Review Kaggle license before reuse.")


if __name__ == "__main__":
    download()
