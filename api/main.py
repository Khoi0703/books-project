from contextlib import asynccontextmanager

from fastapi import FastAPI

from api.database import DATA_FILE, load_books
from api.routes import router as books_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Load books from books_with_country.json when the API starts.
    """

    app.state.books = load_books()

    print(
        f"Loaded {len(app.state.books)} books from: {DATA_FILE}"
    )

    yield


app = FastAPI(
    title="Books REST API",
    description=(
        "REST API for reading, filtering, adding, "
        "and deleting books."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(books_router)


@app.get("/")
def root():
    return {
        "message": "Books API is running.",
        "documentation": "/docs",
    }
