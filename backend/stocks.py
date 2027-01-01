import firebase_admin
from firebase_admin import credentials, firestore
import datetime
import random

cred = credentials.Certificate("finance-simulation-4784a-firebase-adminsdk-fbsvc-1e1c419ff3.json")
stocks_app = firebase_admin.initialize_app(cred, name="stocks-app")  # Maybe refactor later to only use 1 app
db = firestore.client(app=stocks_app)

STOCK_INFO = {
    "AETH": {
        "name": "Aether Dynamics",
        "description": "clean energy & aerospace tech",
        "currentPrice": 184.50,
        "priceHistory": [184.50],
        "notableEvents": [],
    },
    "BRMB": {
        "name": "Bramble & Co.",
        "description": "consumer goods & specialty retail",
        "currentPrice": 52.25,
        "priceHistory": [52.25],
        "notableEvents": [],
    },
    "CBLT": {
        "name": "Cobalt Health Systems",
        "description": "medical devices & diagnostics",
        "currentPrice": 129.80,
        "priceHistory": [129.80],
        "notableEvents": [],
    },
    "DUNE": {
        "name": "Dune Logistics Group",
        "description": "freight & supply-chain automation",
        "currentPrice": 74.10,
        "priceHistory": [74.10],
        "notableEvents": [],
    },
    "EVGB": {
        "name": "Evergreen BioLabs",
        "description": "agricultural biotech",
        "currentPrice": 91.60,
        "priceHistory": [91.60],
        "notableEvents": [],
    },
    "FBIT": {
        "name": "Frostbyte Interactive",
        "description": "video games & cloud entertainment",
        "currentPrice": 148.00,
        "priceHistory": [148.00],
        "notableEvents": [],
    },
    "GRNT": {
        "name": "Granite Financial Holdings",
        "description": "regional banking & credit",
        "currentPrice": 63.45,
        "priceHistory": [63.45],
        "notableEvents": [],
    },
    "HLGR": {
        "name": "Helios Grid Corp",
        "description": "utility storage & smart grids",
        "currentPrice": 46.75,
        "priceHistory": [46.75],
        "notableEvents": [],
    },
    "IWMM": {
        "name": "Ironwood Mining & Metals",
        "description": "industrial metals & materials",
        "currentPrice": 38.90,
        "priceHistory": [38.90],
        "notableEvents": [],
    },
    "JUPR": {
        "name": "Juniper Foods",
        "description": "packaged foods & beverages",
        "currentPrice": 57.30,
        "priceHistory": [57.30],
        "notableEvents": [],
    },
}

def init_stocks_in_firebase():
    for symbol, information in STOCK_INFO.items():
        doc_ref = db.collection("stocks").document(symbol)

        doc_ref.set({
            "name": information["name"],
            "description": information["description"],
            "currentPrice": information["currentPrice"],
            "priceHistory": information["priceHistory"],
            "notableEvents": information["notableEvents"],
        })

def push_to_firebase(stock_info: dict[str, dict]):
    for symbol, information in stock_info.items():
        doc_ref = db.collection("stocks").document(symbol)

        doc_ref.set({
            "name": information["name"],
            "description": information["description"],
            "currentPrice": information["currentPrice"],
            "priceHistory": information["priceHistory"],
            "notableEvents": information["notableEvents"],
        })

def get_stock_info() -> dict[str, dict]:
    docs = db.collection("stocks").stream()
    return {doc.id: (doc.to_dict() or {}) for doc in docs}

def update_stock_prices(event_chance: float = 0.01, max_history: int = 200):
    stocks = get_stock_info() or STOCK_INFO
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    for symbol, info in stocks.items():
        price = float(info.get("currentPrice", 1.0))
        is_event = random.random() < event_chance
        pct = random.uniform(-0.15, 0.20) if is_event else random.uniform(-0.01, 0.01)
        new_price = max(0.01, round(price * (1 + pct), 2))

        history = list(info.get("priceHistory", [price])) + [new_price]
        events = list(info.get("notableEvents", []))

        if is_event:
            events.append(f"[{now}] {info.get('name', symbol)} moved {pct:+.1%} to ${new_price:.2f}")

        info.update({
            "currentPrice": new_price,
            "priceHistory": history[-max_history:],
            "notableEvents": events,
        })

    push_to_firebase(stocks)

def get_prices() -> dict[str, float]:
    current_info = get_stock_info()
    currentPrices = {symbol: information["currentPrice"] for symbol, information in current_info.items()}
    return currentPrices

# if __name__ == "__main__":
#     init_stocks_in_firebase()