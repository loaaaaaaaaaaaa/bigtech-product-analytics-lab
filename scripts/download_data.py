"""Download or verify the two public datasets used in the project."""

from __future__ import annotations

from pathlib import Path
import hashlib
import sys
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.config import COOKIE_PATH, RETAIL_PATH, ensure_directories


COOKIE_URL = (
    "https://raw.githubusercontent.com/ryanschaub/"
    "Mobile-Games-A-B-Testing-with-Cookie-Cats/"
    "ad75e91cd0d5a6e6ca2197e4d8f2ed65a2994e54/"
    "cookie_cats.csv"
)
RETAIL_URLS = (
    (
        "https://raw.githubusercontent.com/tanersekmen/"
        "association_rule_learning/"
        "b7639c99c64172b38a3be806e83239f9f81e3de0/"
        "online_retail.xlsx"
    ),
    "https://archive.ics.uci.edu/ml/machine-learning-databases/"
    "00502/online_retail_II.xlsx",
)
EXPECTED_HASHES = {
    "cookie_cats.csv": "5AB54D761FBDDCD50DE7B88E4EAF7837CBA4569474F50C043A4D17EE342C46BD",
    "online_retail_II.xlsx": "C90A3A4A27A1F41CCF136ECD457D626879F2E08E5EBA06F8619CD403F1DC1430",
}


def download(url: str, target: Path) -> None:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=180) as response, target.open("wb") as handle:
        while chunk := response.read(1024 * 1024):
            handle.write(chunk)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest().upper()


def main() -> None:
    ensure_directories()
    if not COOKIE_PATH.exists():
        print("Downloading Cookie Cats...")
        download(COOKIE_URL, COOKIE_PATH)
    if not RETAIL_PATH.exists() or RETAIL_PATH.stat().st_size < 40_000_000:
        print("Downloading Online Retail II...")
        last_error = None
        for url in RETAIL_URLS:
            try:
                download(url, RETAIL_PATH)
                if RETAIL_PATH.stat().st_size >= 40_000_000:
                    break
            except Exception as error:  # try the public mirror next
                last_error = error
        else:
            raise RuntimeError("Could not download Online Retail II") from last_error
    for path in (COOKIE_PATH, RETAIL_PATH):
        actual = sha256(path)
        expected = EXPECTED_HASHES[path.name]
        if actual != expected:
            path.unlink()
            raise RuntimeError(f"Checksum mismatch for {path.name}: {actual}")
    print(f"Cookie Cats: {COOKIE_PATH} ({COOKIE_PATH.stat().st_size:,} bytes)")
    print(f"Online Retail II: {RETAIL_PATH} ({RETAIL_PATH.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
