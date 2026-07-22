from typing import Any
from urllib.parse import urljoin

from playwright.sync_api import (
    Browser,
    Page,
    TimeoutError as PlaywrightTimeoutError,
    sync_playwright,
)

from rpa.config import (
    HEADLESS,
    PAGE_TIMEOUT_MILLISECONDS,
    WIKIPEDIA_URL,
)


def _search_one_book(
    page: Page,
    title: str,
) -> str:
    """
    Search one book title on Wikipedia and return the first result URL.

    When Wikipedia redirects directly to an article, the current article
    URL is returned. When a search result page appears, the first result
    link is returned. If no result exists, return 'No result'.
    """

    try:
        page.goto(
            WIKIPEDIA_URL,
            wait_until="domcontentloaded",
        )

        search_box = page.locator(
            'input[name="search"]'
        ).first

        search_box.fill(title)
        search_box.press("Enter")

        page.wait_for_load_state("domcontentloaded")

        current_url = page.url

        # Wikipedia sometimes redirects directly to an article.
        if (
            "/wiki/" in current_url
            and "/wiki/Special:" not in current_url
        ):
            return current_url

        # Otherwise, Wikipedia displays a search-results page.
        first_result = page.locator(
            "ul.mw-search-results "
            "li.mw-search-result "
            "div.mw-search-result-heading a"
        ).first

        if first_result.count() == 0:
            return "No result"

        href = first_result.get_attribute("href")

        if not href:
            return "No result"

        return urljoin(
            "https://en.wikipedia.org",
            href,
        )

    except PlaywrightTimeoutError:
        return "No result"
    except Exception as exc:
        print(
            f"  Wikipedia search failed for {title!r}: {exc}"
        )
        return "No result"


def collect_wikipedia_urls(
    books: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """
    Open Chromium and search Wikipedia for every five-star book.
    """

    enriched_books: list[dict[str, Any]] = []

    with sync_playwright() as playwright:
        browser: Browser = playwright.chromium.launch(
            headless=HEADLESS,
        )

        page = browser.new_page()
        page.set_default_timeout(
            PAGE_TIMEOUT_MILLISECONDS
        )

        total = len(books)

        for index, book in enumerate(books, start=1):
            title = str(book.get("title", "")).strip()

            print(
                f"[{index}/{total}] Searching Wikipedia: "
                f"{title}"
            )

            wikipedia_url = _search_one_book(
                page,
                title,
            )

            result = dict(book)
            result["wikipedia_url"] = wikipedia_url
            enriched_books.append(result)

            print(f"    Result: {wikipedia_url}")

        browser.close()

    return enriched_books
