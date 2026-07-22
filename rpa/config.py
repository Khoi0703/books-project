from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

API_URL = "http://127.0.0.1:8000/books"
WIKIPEDIA_URL = "https://en.wikipedia.org/"
REPORT_DIR = BASE_DIR / "reports"
REPORT_FILE = REPORT_DIR / "five_star_books_report.xlsx"

# True: browser runs silently in the background.
# False: browser window is displayed for demonstration/debugging.
HEADLESS = True

API_TIMEOUT_SECONDS = 30
PAGE_TIMEOUT_MILLISECONDS = 30_000
