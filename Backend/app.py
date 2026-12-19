import os
import requests

from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

PAYSTACK_SECRET_KEY = os.getenv("PAYSTACK_SECRET_KEY")

app = Flask(__name__)
CORS(app)

# Official product catalogue and prices
PRODUCTS = {
    "Bakhour Yamany": {
        "400ml": 22000,
        "200ml": 11000,
        "100ml": 5500,
        "50ml": 3000
    },

    "Boss Lady": {
        "500ml": 30000,
        "250ml": 15000,
        "100ml": 6000,
        "50ml": 3000
    },

    "Cous-Cous": {
        "500ml": 25000,
        "250ml": 12500,
        "100ml": 5000,
        "50ml": 2500
    },

    "Dorot": {
        "400ml": 20000,
        "200ml": 10000,
        "100ml": 5000,
        "50ml": 2500
    },

    "Gabgab": {
        "500ml": 25000,
        "250ml": 12500,
        "100ml": 5500,
        "50ml": 2500
    },

    "Hano": {
        "500ml": 18000,
        "250ml": 9000,
        "100ml": 3600,
        "50ml": 2000
    },

    "Haawii/Tafarchet": {
        "400ml": 22000,
        "200ml": 11000,
        "100ml": 5500,
        "50ml": 3000
    },

    "Halut": {
        "500ml": 25000,
        "250ml": 12500,
        "100ml": 5000,
        "50ml": 2500
    },

    "Kajiji": {
        "500ml": 17000,
        "250ml": 8500,
        "100ml": 3500,
        "50ml": 2000
    },

    "Malika": {
        "500ml": 22000,
        "250ml": 11000,
        "100ml": 5500,
        "50ml": 3000
    },

    "Meenad's Exclusive": {
        "500ml": 25000,
        "250ml": 12500,
        "100ml": 5000,
        "50ml": 2500
    },

    "Meenad's Jollof": {
        "400ml": 21000,
        "200ml": 10500,
        "100ml": 5000,
        "50ml": 2500
    },

    "Meenad's Mélange": {
        "400ml": 20000,
        "200ml": 10000,
        "100ml": 5000,
        "50ml": 2500
    },

    "Meenad's Oudh": {
        "500ml": 25000,
        "250ml": 12500,
        "100ml": 5000,
        "50ml": 2500
    },

    "Meenad's Signature": {
        "500ml": 22000,
        "250ml": 11000,
        "100ml": 5000,
        "50ml": 2500
    },

    "Sandal Bangé": {
        "400ml": 18000,
        "200ml": 9000,
        "100ml": 4500,
        "50ml": 2250
    },

    "Sandal Flakes": {
        "400ml": 17000,
        "200ml": 8500,
        "100ml": 4500,
        "50ml": 2250
    },

    "Sandal Original": {
        "500ml": 25000,
        "250ml": 12500,
        "100ml": 5000,
        "50ml": 2500
    },

    "Sandal Plush": {
        "500ml": 20000,
        "250ml": 10000,
        "100ml": 4000,
        "50ml": 2000
    }
}

def calculate_cart_total(cart):
    if not isinstance(cart, list) or not cart:
        raise ValueError("Your cart is empty or invalid.")

    total = 0

    for item in cart:
        if not isinstance(item, dict):
            raise ValueError("Invalid cart item.")

        name = item.get("name")
        size = item.get("size")
        quantity = item.get("quantity")

        # Check if the product exists
        if name not in PRODUCTS:
            raise ValueError(f"Product '{name}' does not exist.")

        # Check if the selected size is available
        if size not in PRODUCTS[name]:
            raise ValueError(f"Size '{size}' is unavailable for {name}.")

        # Validate quantity
        if (
            isinstance(quantity, bool)
            or not isinstance(quantity, int)
            or quantity < 1
            or quantity > 99
        ):
            raise ValueError("Invalid product quantity.")

        # Calculate using the official backend price
        price = PRODUCTS[name][size]
        total += price * quantity

    return total


@app.route("/api/initialize-payment", methods=["POST"])
def initialize_payment():
    data = request.get_json(silent=True) or {}

    # Get customer information
    customer_name = data.get("name")
    customer_phone = data.get("phone")
    customer_email = data.get("email")

    # Get cart
    cart = data.get("cart")

    # Validate customer information
    if not all([customer_name, customer_phone, customer_email]):
        return jsonify({"error": "Please provide all customer details."}), 400

    # Calculate the total using backend prices
    try:
        total = calculate_cart_total(cart)
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    # Check that the Paystack key is available
    if not PAYSTACK_SECRET_KEY:
        return jsonify({"error": "Payment service is not configured."}), 500

    # Prepare Paystack payment request
    payment_data = {
        "email": customer_email,
        "amount": total * 100,
        "currency": "NGN",
        "callback_url": "http://127.0.0.1:5000/api/payment/callback",
        "metadata": {
            "customer_name": customer_name,
            "customer_phone": customer_phone,
            "cart": cart
        }
    }

    try:
        response = requests.post(
            "https://api.paystack.co/transaction/initialize",
            headers={
                "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
                "Content-Type": "application/json"
            },
            json=payment_data,
            timeout=30
        )

        result = response.json()

        if response.status_code != 200 or not result.get("status"):
            return jsonify({
                "error": "Unable to initialise payment. Please try again."
            }), 502

        return jsonify({
            "authorization_url": result["data"]["authorization_url"],
            "reference": result["data"]["reference"]
        })

    except requests.RequestException:
        return jsonify({
            "error": "Could not connect to the payment service."
        }), 502


PICKUP_LOCATION = (
    "No. 6, Ilesha Close, Area 3, Garki, Abuja, Nigeria"
)


def calculate_delivery_fee(distance_km):
    if distance_km < 0:
        raise ValueError("Distance cannot be negative.")

    if distance_km <= 5:
        return 1500
    elif distance_km <= 10:
        return 2000
    elif distance_km <= 25:
        return 3500
    else:
        return 6500


@app.route("/")
def home():
    return "Meenad's Fragrances backend is running!"


@app.route("/api/delivery-fee", methods=["POST"])
def delivery_fee():
    data = request.get_json(silent=True) or {}

    # Prototype only: this is a test distance, not a real route.
    try:
        distance_km = float(data.get("distance_km"))
    except (TypeError, ValueError):
        return jsonify({"error": "Enter a valid test distance."}), 400

    if not 0 <= distance_km <= 50:
        return jsonify({
            "error": "Test distance must be between 0 and 50 km."
        }), 400

    fee = calculate_delivery_fee(distance_km)

    return jsonify({
        "test_mode": True,
        "distance_km": distance_km,
        "delivery_fee": fee,
        "currency": "NGN"
    })

print("Paystack key loaded:", bool(PAYSTACK_SECRET_KEY))

if __name__ == "__main__":
    app.run(debug=True)
