# Price Tracker API 🕷️📈

A production-ready API built with Python and Flask that automatically scrapes product prices from e-commerce websites, stores the historical data in PostgreSQL, and provides endpoints to track price changes over time.

## ✨ Features
- **Web Scraping:** Automatically extracts prices using `requests` and `BeautifulSoup`.
- **Price History:** Stores every price check in a PostgreSQL database to track fluctuations.
- **RESTful API:** Clean endpoints to trigger scraping and view historical data.
- **Relational Database:** Uses SQLAlchemy ORM with a One-to-Many relationship (Product -> PriceHistory).

## 🛠️ Tech Stack
- **Backend:** Python 3, Flask
- **Database:** PostgreSQL
- **Scraping:** BeautifulSoup4, Requests
- **ORM:** Flask-SQLAlchemy

## 🚀 How to Run Locally
1. Clone the repo:
   ```bash
   git clone https://github.com/mynnjfy31-hub/price-tracker-api.git