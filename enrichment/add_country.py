import json
import os
import random
import time

import requests
from dotenv import load_dotenv

load_dotenv()

# Get the root directory of the project
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

# Output directory
OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "output"
)

# Input file from Part 1
INPUT_FILE = os.path.join(
    OUTPUT_DIR,
    "sequential_art_books.json"
)

# Output file for Part 2
OUTPUT_JSON = os.path.join(
    OUTPUT_DIR,
    "books_with_country.json"
)

# Cache file for country data
COUNTRIES_CACHE_FILE = os.path.join(
    OUTPUT_DIR,
    "countries_cache.json"
)

# API configuration
# Get API key from .env
REST_COUNTRIES_API_KEY = os.getenv(
    "REST_COUNTRIES_API_KEY"
)

if not REST_COUNTRIES_API_KEY:
    raise ValueError(
        "REST_COUNTRIES_API_KEY is not configured in the .env file."
    )


# REST Countries API endpoint
# Only request the country common names
REST_COUNTRIES_URL = (
    "https://api.restcountries.com/countries/v5"
    "?response_fields=names.common"
)

# API authentication header
API_HEADERS = {
    "Authorization": (
        f"Bearer {REST_COUNTRIES_API_KEY}"
    )
}

# Cache country data for 24 hours
CACHE_MAX_AGE_SECONDS = 24 * 60 * 60

# Load countries from cache

def load_cached_countries():
    """
    Load country names from the local cache if the cache exists
    and is less than 24 hours old.

    Returns:
        list: Cached country names.
        None: If the cache does not exist, is expired,
              or contains invalid data.
    """

    # Check if cache file exists
    if not os.path.exists(
        COUNTRIES_CACHE_FILE
    ):
        return None

    # Calculate cache age
    cache_age = (
        time.time()
        - os.path.getmtime(
            COUNTRIES_CACHE_FILE
        )
    )

    # Cache expired
    if cache_age > CACHE_MAX_AGE_SECONDS:
        print(
            "Country cache has expired. "
            "Fetching fresh data from API..."
        )

        return None

    try:

        with open(
            COUNTRIES_CACHE_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            countries = json.load(f)

        # Validate cached data
        if (
            isinstance(countries, list)
            and countries
        ):

            print(
                f"Using cached country list "
                f"({len(countries)} countries)."
            )

            return countries

    except (
        json.JSONDecodeError,
        OSError
    ) as exc:

        print(
            f"Warning: Could not read country cache: "
            f"{exc}"
        )

    return None

# Fetch country data from REST Countries API

def fetch_countries():
    """
    Fetch country common names from REST Countries API.

    The function first checks the local cache.
    If no valid cache exists, it calls the API.

    Returns:
        list: A list of country common names.
    """

    # Try to load countries from cache
    cached_countries = load_cached_countries()

    if cached_countries:
        return cached_countries

    print(
        "Fetching country data from "
        "REST Countries API..."
    )

    try:

        # Send GET request to API
        response = requests.get(
            REST_COUNTRIES_URL,
            headers=API_HEADERS,
            timeout=15
        )

        # Raise exception for HTTP errors
        response.raise_for_status()

        # Convert response to JSON
        response_data = response.json()

        data = response_data.get(
            "data",
            {}
        )

        country_objects = data.get(
            "objects",
            []
        )

        # Validate API response
        if not isinstance(
            country_objects,
            list
        ):
            raise ValueError(
                "Invalid API response: "
                "'data.objects' is not a list."
            )

        countries = []

        # Extract common country names
        for country in country_objects:

            if not isinstance(
                country,
                dict
            ):
                continue

            names = country.get(
                "names",
                {}
            )

            if not isinstance(
                names,
                dict
            ):
                continue

            common_name = names.get(
                "common"
            )

            if common_name:
                countries.append(
                    common_name
                )

        # Remove duplicate country names
        # and sort alphabetically
        countries = sorted(
            set(countries)
        )

        # Make sure API returned usable data
        if not countries:
            raise ValueError(
                "API returned no usable country names."
            )

        print(
            f"Successfully retrieved "
            f"{len(countries)} countries."
        )

        # Save country list to cache
        with open(
            COUNTRIES_CACHE_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                countries,
                f,
                ensure_ascii=False,
                indent=2
            )

        print(
            f"Country data cached to: "
            f"{COUNTRIES_CACHE_FILE}"
        )

        return countries

    except requests.RequestException as exc:

        raise RuntimeError(
            "Failed to retrieve countries "
            f"from REST Countries API: {exc}"
        ) from exc

    except (
        ValueError,
        json.JSONDecodeError
    ) as exc:

        raise RuntimeError(
            f"Invalid country data received from API: "
            f"{exc}"
        ) from exc


# Load books from Part 1

def load_books(path):
    """
    Load scraped book data from Part 1.

    Args:
        path (str): Path to the input JSON file.

    Returns:
        list: List of books.
    """

    # Check if input file exists
    if not os.path.exists(
        path
    ):
        raise FileNotFoundError(
            f"Input file not found: {path}"
        )

    # Load JSON data
    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        books = json.load(f)

    # Validate input data
    if not isinstance(
        books,
        list
    ):
        raise ValueError(
            "Input JSON must contain a list of books."
        )

    print(
        f"Loaded {len(books)} books "
        f"from Part 1."
    )

    return books

# Enrich books with random publisher country

def enrich_books(
    books,
    countries
):
    """
    Assign a random country as publisher_country
    to each book.

    Args:
        books (list): Book data from Part 1.
        countries (list): Country names retrieved from API.

    Returns:
        list: Enriched book data.
    """

    # Make sure country list is not empty
    if not countries:
        raise ValueError(
            "Country list is empty."
        )

    enriched_books = []

    for book in books:

        # Copy all original book data
        enriched_book = book.copy()

        # Assign a random country
        enriched_book[
            "publisher_country"
        ] = random.choice(
            countries
        )

        enriched_books.append(
            enriched_book
        )

    return enriched_books


# Save output JSON

def save_json(
    data,
    path
):
    """
    Save data to a JSON file.

    Args:
        data: Data to save.
        path (str): Output file path.
    """

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )

    print(
        f"Data saved successfully to: "
        f"{path}"
    )
    
# Main

if __name__ == "__main__":

    print("=" * 60)
    print(
        "Starting Part 2: Country Enrichment"
    )
    print("=" * 60)

    try:

        # Step 1:
        # Fetch country names from REST Countries API
        countries = fetch_countries()

        # Step 2:
        # Load books scraped in Part 1
        books = load_books(
            INPUT_FILE
        )

        # Step 3:
        # Assign a random publisher country
        # to each book
        enriched_books = enrich_books(
            books,
            countries
        )

        # Step 4:
        # Save enriched books
        save_json(
            enriched_books,
            OUTPUT_JSON
        )

        # Final summary
        print("=" * 60)
        print(
            "Process completed successfully!"
        )
        print(
            f"Books processed: "
            f"{len(enriched_books)}"
        )
        print(
            f"Countries available: "
            f"{len(countries)}"
        )
        print(
            f"Output file: "
            f"{OUTPUT_JSON}"
        )
        print("=" * 60)

    except Exception as exc:

        print("=" * 60)
        print(
            "Process failed."
        )
        print(
            f"Error: {exc}"
        )
        print("=" * 60)