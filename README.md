# Price Tracker API 🕷️📈

A production-ready Flask API that scrapes product prices from e-commerce websites, stores historical data in PostgreSQL, and tracks price changes over time.

Built with lessons learned from real production experience — including proper price normalization, change detection, and loud failure alerts.

## ✨ Features

- **Web Scraping:** Extracts prices using `requests` + `BeautifulSoup` with a custom User-Agent and timeouts.
- **Price Normalization:** Handles Persian/Arabic digits (`١٢٩٩`), European format (`1.299,00`), US format (`1,299.00`), and multiple currency symbols (`£`, `$`, `€`).
- **Change Detection:** Only stores a new price record when the price actually changes — no duplicate history rows.
- **Loud Alerts:** A failed scrape logs a `CRITICAL` message and returns HTTP `502` with a `SCRAPER_FAILED` flag (instead of failing silently).
- **Price History:** View the full timeline of a product's price changes.
- **PostgreSQL + SQLAlchemy ORM:** One-to-Many relationship between `Product` and `PriceHistory`.

## 🛠️ Tech Stack

- **Backend:** Python 3, Flask
- **Database:** PostgreSQL
- **ORM:** Flask-SQLAlchemy
- **Scraping:** BeautifulSoup4, Requests
- **Logging:** Python `logging` module

## 🚀 How to Run Locally

1. Clone the repo:
   ```bash
   git clone https://github.com/mynnjfy31-hub/price-tracker-api.git
   cd price-tracker-api