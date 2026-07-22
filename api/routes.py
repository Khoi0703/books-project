from urllib.parse import unquote

from fastapi import APIRouter, HTTPException, Query, Request, status

from api.database import save_books
from api.models import Book


router = APIRouter(
    prefix="/books",
    tags=["Books"],
)


@router.get("")
def get_books(
    request: Request,
    country: str | None = Query(
        default=None,
        description="Filter books by publisher country",
    ),
):
    """
    Return all books.

    When the country query parameter is provided, return only books
    whose publisher_country matches that country.
    """

    books = request.app.state.books

    if country is None:
        return books

    normalized_country = country.strip().casefold()

    filtered_books = [
        book
        for book in books
        if str(book.get("publisher_country", "")).strip().casefold()
        == normalized_country
    ]

    return filtered_books


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
)
def add_book(
    book: Book,
    request: Request,
):
    """
    Add a new book to the list and save it to the JSON file.
    """

    books = request.app.state.books

    title_exists = any(
        str(existing_book.get("title", "")).strip().casefold()
        == book.title.strip().casefold()
        for existing_book in books
    )

    if title_exists:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A book with this title already exists.",
        )

    new_book = book.model_dump(mode="json")
    books.append(new_book)
    save_books(books)

    return {
        "message": "Book added successfully.",
        "book": new_book,
    }


@router.delete("/{title_id}")
def delete_book(
    title_id: str,
    request: Request,
):
    """
    Delete a book by its title.

    The assignment calls the path parameter title_id, but the value
    represents the full book title.
    """

    books = request.app.state.books

    decoded_title = unquote(title_id).strip().casefold()

    book_index = next(
        (
            index
            for index, book in enumerate(books)
            if str(book.get("title", "")).strip().casefold()
            == decoded_title
        ),
        None,
    )

    if book_index is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found.",
        )

    deleted_book = books.pop(book_index)
    save_books(books)

    return {
        "message": "Book deleted successfully.",
        "book": deleted_book,
    }
