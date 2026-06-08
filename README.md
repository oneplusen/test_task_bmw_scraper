# BMW UK Used Cars Scraper

Scrapy project that collects used car listings from [BMW UK Approved Used Cars](https://usedcars.bmw.co.uk/) and stores them in SQLite.

## Requirements

- Python 3.10+
- Scrapy (see `requirements.txt`)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Run the spider from the project root:

```bash
cd bmw_scraper
scrapy crawl bmw_cars
```

The spider:

1. Opens the first 5 pages of search results (`size=23`, cash payment).
2. Follows each listing to its detail page (`/vehicle/{advert_id}`).
3. Extracts vehicle data from the server-rendered `UVL.AD` payload on the detail page.
4. Validates and cleans items, then stores them in `bmw_cars.db`.

Search results are loaded dynamically in the browser, so listing links are resolved through BMW's `/vehicle/api/list/` endpoint after obtaining a CSRF token from the start page.

## Database

- File: `bmw_cars.db`
- Table: `cars`
- Duplicates are skipped by unique `registration` (number plate).

## Bonus Features

- **Random User-Agent middleware** — rotates among 6 browser user agents (DEBUG logging).
- **Validation pipeline** — drops items missing required fields; normalizes mileage and fuel before SQLite storage.

## Project Structure

```
bmw_scraper/
├── scrapy.cfg
└── bmw_scraper/
    ├── items.py
    ├── middlewares.py
    ├── pipelines.py
    ├── settings.py
    └── spiders/
        └── bmw_cars.py
```
