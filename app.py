from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:1234@localhost/price_tracker'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(500), unique=True, nullable=False)
    name = db.Column(db.String(200), nullable=True)
    prices = db.relationship('PriceHistory', backref='product', lazy=True)


class PriceHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    price = db.Column(db.Float, nullable=False)
    checked_at = db.Column(db.DateTime, default=datetime.utcnow)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)


PERSIAN_ARABIC_DIGITS = '۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩'
ENGLISH_DIGITS = '01234567890123456789'
DIGIT_TRANSLATION = str.maketrans(PERSIAN_ARABIC_DIGITS, ENGLISH_DIGITS)
CURRENCY_SYMBOLS = ['£', '$', '€', '¥', 'Â', 'ریال', 'تومان']


def normalize_price(raw_text):
    text = raw_text.strip().translate(DIGIT_TRANSLATION)
    for symbol in CURRENCY_SYMBOLS:
        text = text.replace(symbol, '')
    text = text.strip()

    if ',' in text and '.' in text:
        if text.rfind(',') > text.rfind('.'):
            text = text.replace('.', '').replace(',', '.')
        else:
            text = text.replace(',', '')
    elif ',' in text:
        after_comma = text.split(',')[-1]
        if len(after_comma) == 3:
            text = text.replace(',', '')
        else:
            text = text.replace(',', '.')
    elif '.' in text:
        after_dot = text.split('.')[-1]
        if len(after_dot) == 3:
            text = text.replace('.', '')

    return float(text)


def scrape_price(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        price_element = soup.find('p', class_='price_color')
        if price_element:
            return normalize_price(price_element.text)
        return None
    except Exception as e:
        logging.error(f"Scraping error for {url}: {e}")
        return None


@app.route('/')
def home():
    return jsonify({"message": "Price Tracker API is running!"})


@app.route('/track', methods=['POST'])
def track_product():
    data = request.get_json()
    if not data or not data.get('url'):
        return jsonify({"error": "URL is required"}), 400

    url = data['url']
    product = Product.query.filter_by(url=url).first()

    if not product:
        product = Product(url=url, name="Test Product")
        db.session.add(product)
        db.session.commit()

    current_price = scrape_price(url)

    if current_price is None:
        logging.critical(f"ALERT: scraper returned 0 rows for {url} — selectors may have changed!")
        return jsonify({
            "error": "Could not extract price from URL",
            "alert": "SCRAPER_FAILED",
            "hint": "Selectors may have changed. Check the page structure."
        }), 502

    last_record = PriceHistory.query.filter_by(product_id=product.id).order_by(PriceHistory.checked_at.desc()).first()

    if last_record and last_record.price == current_price:
        return jsonify({
            "message": "Price unchanged - no new record stored",
            "product_id": product.id,
            "current_price": current_price,
            "last_checked": last_record.checked_at.strftime("%Y-%m-%d %H:%M:%S")
        }), 200

    new_price = PriceHistory(price=current_price, product_id=product.id)
    db.session.add(new_price)
    db.session.commit()

    return jsonify({
        "message": "Price changed - tracked successfully",
        "product_id": product.id,
        "current_price": current_price,
        "previous_price": last_record.price if last_record else None
    }), 201


@app.route('/history/<int:product_id>', methods=['GET'])
def get_price_history(product_id):
    product = Product.query.get_or_404(product_id)
    history = PriceHistory.query.filter_by(product_id=product_id).order_by(PriceHistory.checked_at.desc()).all()

    result = []
    for entry in history:
        result.append({
            "price": entry.price,
            "date": entry.checked_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify({
        "product_name": product.name,
        "url": product.url,
        "history": result
    }), 200


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)