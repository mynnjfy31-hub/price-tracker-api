from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import requests
from bs4 import BeautifulSoup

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

def scrape_price(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # این سایت تستی قیمت رو توی تگ <p> با کلاس price_color گذاشته
        price_element = soup.find('p', class_='price_color')
        
        if price_element:
            # علامت پوند (£) و کاماها رو پاک می‌کنیم
            price_text = price_element.text.strip().replace('Â£', '').replace('£', '').replace(',', '')
            return float(price_text)
        return None
    except Exception as e:
        print(f"Scraping Error: {e}")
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
    
    if current_price is not None:
        new_price = PriceHistory(price=current_price, product_id=product.id)
        db.session.add(new_price)
        db.session.commit()
        return jsonify({
            "message": "Price tracked successfully",
            "product_id": product.id,
            "current_price": current_price
        }), 201
    else:
        return jsonify({"error": "Could not extract price from URL"}), 400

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