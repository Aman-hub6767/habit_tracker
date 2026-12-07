import json
import os

DATA_FILE = os.path.join("data", "habits.json")


def load_data():
    """Return the data dict. If the file does not exist, return empty data."""
    if not os.path.exists(DATA_FILE):
        return {"habits": [], "logs": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    """Write the data dict to the JSON file."""
    os.makedirs("data", exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)