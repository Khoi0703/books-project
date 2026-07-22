# Books Project

A multi-part application for scraping, enriching, and serving books data.

## Project Structure

```
books-project/
├── README.md                     # This file
├── requirements.txt              # Python dependencies
├── docker-compose.yml            # Docker composition
├── Dockerfile                    # Docker image definition
├── .env.example                  # Environment variables example
├── scraper/
│   └── scrape_books.py          # Part 1: Web scraper
├── enrichment/
│   └── add_country.py           # Part 2: Data enrichment
├── api/
│   ├── main.py                  # Part 3: FastAPI app
│   ├── models.py                # Pydantic schemas
│   ├── storage.py               # Data persistence
│   └── tests/
│       └── test_api.py          # API tests
├── rpa/
│   └── bot.py                   # Part 4: RPA bot
├── data/
│   ├── travel_books.csv         # Part 1 output
│   ├── books_with_country.json  # Part 2 output
│   └── report.xlsx              # Part 4 output
├── html_backup/                 # Part 1 HTML cache
└── docs/
    ├── SOP.md                   # Standard operating procedures
    └── architecture.mmd         # Architecture diagram
```

## Setup

### Prerequisites
- Python 3.11+
- pip or conda

### Installation

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy and configure environment:
   ```bash
   cp .env.example .env
   ```

## Running the Project

### Part 1: Web Scraper
Fetches books data and saves to CSV/JSON:
```bash
python scraper/scrape_books.py
```

### Part 2: Data Enrichment
Enriches books with country information:
```bash
python enrichment/add_country.py
```

### Part 3: FastAPI Server
Starts the API server:
```bash
python api/main.py
```
API available at: http://localhost:8000

**Endpoints:**
- `GET /` - Health check
- `GET /api/books` - List all books
- `GET /api/books/{id}` - Get specific book

### Part 4: RPA Bot
Generates Excel report:
```bash
python rpa/bot.py
```

## Docker

### Build and Run
```bash
docker-compose up --build
```

### Stop
```bash
docker-compose down
```

## Testing

Run API tests:
```bash
pytest api/tests/ -v
```

## Documentation

- [SOP](docs/SOP.md) - Standard operating procedures
- [Architecture](docs/architecture.mmd) - System architecture diagram

