import json
from pathlib import Path
from typing import Any


# Project root:
# BOOKS-PROJECT/
BASE_DIR = Path(__file__).resolve().parent.parent

# BOOKS-PROJECT/output/books_with_country.json
DATA_FILE = BASE_DIR / "output" / "books_with_country.json"


def load_books() -> list[dict[str, Any]]:
    """
    Load books from books_with_country.json.

    This function is called when the FastAPI application starts.
    """

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Data file not found: {DATA_FILE}"
        )

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            books = json.load(file)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON format in: {DATA_FILE}"
        ) from exc

    if not isinstance(books, list):
        raise ValueError(
            "books_with_country.json must contain a JSON list."
        )

    return books


def save_books(books: list[dict[str, Any]]) -> None:
    """
    Save the current list of books back to the JSON file.
    """

    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            books,
            file,
            ensure_ascii=False,
            indent=2,
        )
