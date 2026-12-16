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

    "Cous Cous": {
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
