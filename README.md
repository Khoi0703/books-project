# Books Data Pipeline, REST API, and RPA Automation

## Project Overview

This project implements a complete Python-based workflow that collects book data, enriches it with publisher-country information, exposes the data through a REST API, and uses Robotic Process Automation (RPA) to search Wikipedia and generate a formatted Excel report.

The project is divided into four main parts:

1. **Web Scraping**  
   Scrape book information from [Books to Scrape](https://books.toscrape.com/).

2. **Data Enrichment**  
   Add a randomly assigned publisher country to each scraped book using country data retrieved from an external API.

3. **REST API**  
   Build a FastAPI application that allows users to retrieve, filter, add, and delete books.

4. **Robotic Process Automation**  
   Call the REST API, filter books with a 5-star rating, search each title on Wikipedia using browser automation, extract the first result URL, and generate an Excel report.

---

## Project Structure

```text
books-project/
│
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   └── routes.py
│
├── enrichment/
│   └── addcountry.py
│
├── scraper/
│   └── scrape_books.py
│
├── rpa/
│   ├── __init__.py
│   ├── api_client.py
│   ├── bot.py
│   ├── config.py
│   ├── excel_report.py
│   └── wikipedia_bot.py
│
├── output/
│   ├── sequential_art_books.json
│   └── books_with_country.json
│
├── reports/
│   └── five_star_books_report.xlsx
│
├── html_backup/
├── run_rpa.py
├── requirements.txt
├── requirements_part4.txt
├── .env
├── .gitignore
└── README.md
```

---

## Technologies Used

- Python
- Requests
- BeautifulSoup
- FastAPI
- Uvicorn
- Pydantic
- Playwright
- XlsxWriter
- JSON
- REST API
- Microsoft Excel

---

# Part 1: Web Scraping

## Purpose

The scraper collects book information from the Sequential Art category on Books to Scrape.

The following fields are extracted:

- Title
- Price
- Availability
- Product page URL
- Star rating

The result is saved to:

```text
output/sequential_art_books.json
```

The HTML content of each individual product page is also saved in:

```text
html_backup/
```

## Mechanism

The scraper uses:

- `requests` to send HTTP GET requests
- `BeautifulSoup` to parse HTML
- CSS selectors to locate book elements
- Pagination logic to move through multiple pages
- A short delay between requests to avoid sending requests too quickly

## Run Part 1

From the project root directory:

```bash
python scraper/scrape_books.py
```

Expected output:

```text
output/sequential_art_books.json
```

---

# Part 2: Data Enrichment

## Purpose

The enrichment script loads the scraped books and adds a new field:

```json
"publisher_country": "Vietnam"
```

Country names are retrieved from an external REST Countries API and cached locally to reduce unnecessary repeated API calls.

The enriched result is saved to:

```text
output/books_with_country.json
```

## Mechanism

The enrichment process performs the following steps:

1. Load the API key from `.env`.
2. Check whether cached country data exists and is still valid.
3. Call the external country API if valid cache data is unavailable.
4. Extract country common names from the API response.
5. Load books from `sequential_art_books.json`.
6. Assign a random publisher country to each book.
7. Save the enriched data to `books_with_country.json`.

## Environment Configuration

Create a `.env` file in the project root:

```env
REST_COUNTRIES_API_KEY=your_api_key_here
```

Do not commit the `.env` file to GitHub.

## Run Part 2

```bash
python enrichment/addcountry.py
```

Expected output:

```text
output/books_with_country.json
```

---

# Part 3: REST API

## Purpose

The REST API exposes the enriched book inventory and supports reading, filtering, adding, and deleting books.

The API is implemented with FastAPI.

## Available Endpoints

### Get all books

```http
GET /books
```

Example:

```text
http://127.0.0.1:8000/books
```

### Filter books by publisher country

```http
GET /books?country=country_name
```

Example:

```text
http://127.0.0.1:8000/books?country=Albania
```

Country matching is case-insensitive.

### Add a new book

```http
POST /books
```

Example request body:

```json
{
  "title": "Data Analytics Handbook",
  "price": "£29.99",
  "availability": "In stock (10 available)",
  "product_page_link": "https://example.com/data-analytics-handbook",
  "star_rating": 5,
  "publisher_country": "Vietnam"
}
```

A successful request returns:

```text
201 Created
```

### Delete a book by title

```http
DELETE /books/{title_id}
```

Although the path parameter is named `title_id` in the assignment, its value represents the complete book title.

Example:

```text
DELETE /books/Data Analytics Handbook
```

## API Mechanism

### Startup Data Loading

When FastAPI starts, it loads all books from:

```text
output/books_with_country.json
```

The loaded list is stored in:

```python
app.state.books
```

This allows all routes to share the current in-memory inventory.

### Data Validation

Pydantic is used to validate books submitted through `POST /books`.

Validation includes:

- Non-empty title
- Non-empty price
- Valid product page URL
- Star rating between 1 and 5
- Non-empty publisher country
- Rejection of unexpected fields

### Data Persistence

After a successful POST or DELETE request, the complete inventory is written back to:

```text
output/books_with_country.json
```

Therefore, changes remain available after restarting the API.

---

## Run the API

### 1. Activate the virtual environment

PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

Command Prompt:

```cmd
venv\Scripts\activate.bat
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

At minimum, the API requires:

```text
fastapi
uvicorn[standard]
pydantic
```

### 3. Start the server

Run this command from the project root:

```bash
uvicorn api.main:app --reload
```

Expected output:

```text
Uvicorn running on http://127.0.0.1:8000
Loaded 60 books from: .../output/books_with_country.json
```

### 4. Open API documentation

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

---

# Part 4: Robotic Process Automation

## Purpose

The RPA bot performs the following workflow automatically without human intervention:

1. Call the FastAPI endpoint `GET /books`.
2. Retrieve the current book inventory.
3. Filter books whose `star_rating` is equal to 5.
4. Open Wikipedia in an automated Chromium browser.
5. Search each 5-star book title.
6. Capture the URL of the first Wikipedia result.
7. Record `No result` when no suitable page is found.
8. Generate a formatted Excel report.

The generated report contains:

- Title
- Price
- Publisher Country
- Wikipedia URL

The output file is saved to:

```text
reports/five_star_books_report.xlsx
```

---

## RPA Mechanism

### API Consumption

The bot uses `requests.get()` to call:

```text
http://127.0.0.1:8000/books
```

The API response must be a JSON list.

### Rule-Based Processing

The bot keeps only records that satisfy:

```python
book.get("star_rating") == 5
```

### Browser Automation

Playwright launches Chromium and navigates to:

```text
https://en.wikipedia.org/
```

For each 5-star book, the bot:

1. Locates the Wikipedia search input.
2. Enters the complete book title.
3. Presses Enter.
4. Waits for the page to load.
5. Checks whether Wikipedia redirected directly to an article.
6. Otherwise, retrieves the first link from the search result list.
7. Returns `No result` if no result can be extracted.

### Automated Reporting

XlsxWriter creates a formatted Excel workbook with:

- A merged report title
- Styled column headers
- Clickable Wikipedia hyperlinks
- Red formatting for `No result`
- Auto-filter
- Frozen header rows
- Adjusted column widths
- Total number of 5-star books

---

## Run the RPA Bot

The FastAPI server must remain active while the bot is running.

### Terminal 1: Start the API

```bash
uvicorn api.main:app --reload
```

Do not close this terminal.

### Terminal 2: Install RPA dependencies

Activate the same virtual environment:

```powershell
venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements_part4.txt
```

Install the Chromium browser used by Playwright:

```bash
playwright install chromium
```

### Run the bot

```bash
python run_rpa.py
```

Expected terminal flow:

```text
Starting Part 4: Robotic Process Automation

Step 1: Retrieving books from the REST API...
Retrieved 60 books.

Step 2: Filtering books with a 5-star rating...
Found 10 five-star books.

Step 3: Searching Wikipedia and extracting URLs...
[1/10] Searching Wikipedia: Example Book
    Result: https://en.wikipedia.org/wiki/Example

Step 4: Generating Excel report...

RPA process completed successfully!
Report saved to: reports/five_star_books_report.xlsx
```

---

## Headless and Visible Browser Modes

By default, the bot runs the browser in the background:

```python
HEADLESS = True
```

This setting is located in:

```text
rpa/config.py
```

To observe the browser automation for debugging or demonstration, change it to:

```python
HEADLESS = False
```

Then run:

```bash
python run_rpa.py
```

---

# Installation

## Clone the Repository

```bash
git clone https://github.com/<your-github-username>/books-project.git
cd books-project
```

## Create a Virtual Environment

```bash
python -m venv venv
```

## Activate the Environment

PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

Command Prompt:

```cmd
venv\Scripts\activate.bat
```

macOS or Linux:

```bash
source venv/bin/activate
```

## Install All Dependencies

```bash
pip install -r requirements.txt
pip install -r requirements_part4.txt
playwright install chromium
```

---

# Complete Execution Order

To run the complete project from beginning to end:

## Step 1: Scrape Books

```bash
python scraper/scrape_books.py
```

## Step 2: Enrich Books with Publisher Countries

```bash
python enrichment/addcountry.py
```

## Step 3: Start the REST API

```bash
uvicorn api.main:app --reload
```

## Step 4: Run the RPA Bot in Another Terminal

```bash
python run_rpa.py
```

## Step 5: Open the Report

```text
reports/five_star_books_report.xlsx
```

---

# Error Handling

The project includes error handling for common failures.

## API Is Not Running

If the RPA bot cannot connect to FastAPI, it raises an error indicating that the API must be available at:

```text
http://127.0.0.1:8000/books
```

## Missing JSON File

The API raises an error if this file does not exist:

```text
output/books_with_country.json
```

## Invalid JSON

The API validates that the data file contains a valid JSON list.

## Duplicate Book Title

`POST /books` returns:

```text
409 Conflict
```

when another book already has the same title.

## Book Not Found

`DELETE /books/{title_id}` returns:

```text
404 Not Found
```

when the requested title does not exist.

## Wikipedia Search Failure

When a page cannot be found or a browser timeout occurs, the report records:

```text
No result
```

---

# API Testing

The API can be tested through Swagger UI:

```text
http://127.0.0.1:8000/docs
```

Example successful status codes:

| Operation | Status |
|---|---:|
| Get all books | `200 OK` |
| Filter by country | `200 OK` |
| Add a book | `201 Created` |
| Delete a book | `200 OK` |
| Duplicate title | `409 Conflict` |
| Missing book | `404 Not Found` |

---

# Output Files

| File | Description |
|---|---|
| `output/sequential_art_books.json` | Raw scraped book data |
| `output/books_with_country.json` | Enriched inventory used by the API |
| `reports/five_star_books_report.xlsx` | Final RPA-generated Excel report |
| `html_backup/` | Saved HTML copies of product pages |

---

# Notes

- The API must be running before starting the RPA bot.
- The RPA bot retrieves the current inventory from the API rather than reading the JSON file directly.
- POST and DELETE operations update the JSON file.
- The `.env` file should not be committed to GitHub.
- The `venv/` directory should not be committed to GitHub.
- Wikipedia search results may vary depending on title ambiguity and Wikipedia content.
- The project is intended for educational and demonstration purposes.

---

# Author

**Nguyen Dang Khoi**  
Data Science Graduate  
VNUHCM – University of Science
