from typing import Any

import requests

from rpa.config import API_TIMEOUT_SECONDS, API_URL


def fetch_books() -> list[dict[str, Any]]:
    """
    Call the Part 3 REST API and return the current book inventory.
    """

    try:
        response = requests.get(
            API_URL,
            timeout=API_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(
            "Could not retrieve books from the API. "
            "Make sure FastAPI is running at "
            f"{API_URL}"
        ) from exc

    try:
        books = response.json()
    except requests.JSONDecodeError as exc:
        raise RuntimeError(
            "The API response is not valid JSON."
        ) from exc

    if not isinstance(books, list):
        raise RuntimeError(
            "The API must return a JSON list of books."
        )

    return books


def filter_five_star_books(
    books: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Keep only books whose star_rating is exactly 5.
    """

    return [
        book
        for book in books
        if book.get("star_rating") == 5
    ]
