from rpa.api_client import (
    fetch_books,
    filter_five_star_books,
)
from rpa.config import REPORT_FILE
from rpa.excel_report import create_excel_report
from rpa.wikipedia_bot import collect_wikipedia_urls


def run_bot() -> None:
    """
    Execute the complete Part 4 RPA workflow.
    """

    print("=" * 65)
    print("Starting Part 4: Robotic Process Automation")
    print("=" * 65)

    # Step 1: Consume the Part 3 REST API.
    print("\nStep 1: Retrieving books from the REST API...")
    books = fetch_books()
    print(f"Retrieved {len(books)} books.")

    # Step 2: Apply the five-star business rule.
    print("\nStep 2: Filtering books with a 5-star rating...")
    five_star_books = filter_five_star_books(books)
    print(
        f"Found {len(five_star_books)} five-star books."
    )

    # Step 3 and Step 4: Automate Wikipedia and extract URLs.
    print(
        "\nStep 3: Searching Wikipedia and extracting URLs..."
    )
    books_with_urls = collect_wikipedia_urls(
        five_star_books
    )

    # Step 5: Generate the formatted Excel report.
    print("\nStep 4: Generating Excel report...")
    create_excel_report(books_with_urls)

    print("\n" + "=" * 65)
    print("RPA process completed successfully!")
    print(f"Report saved to: {REPORT_FILE}")
    print("=" * 65)


if __name__ == "__main__":
    run_bot()
