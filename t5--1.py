"""Small Flask API for reading grower bills with per-person access checks."""

import csv
import os
from datetime import date
from pathlib import Path

from flask import Flask, jsonify, request


BASE_DIR = Path(__file__).resolve().parent


def read_csv(filename):
    with (BASE_DIR / "data" / filename).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def create_app():
    app = Flask(__name__)
    today = date.fromisoformat(os.getenv("DV_TODAY", date.today().isoformat()))
    growers = {row["grower_code"]: row for row in read_csv("growers.csv")}
    access = read_csv("access.csv")
    raw_bills = read_csv("bills.csv")

    # Keep only the most recently corrected version of each bill.
    latest = {}
    for bill in raw_bills:
        key = (bill["grower_code"], bill["cycle"])
        if key not in latest or int(bill["version"]) > int(latest[key]["version"]):
            latest[key] = bill
    bills_by_grower = {}
    for bill in latest.values():
        bills_by_grower.setdefault(bill["grower_code"], []).append({
            "cycle": bill["cycle"],
            "kg": bill["kg"],
            "gross": bill["gross_inr"],
            "deductions": bill["deductions_inr"],
            "net": bill["net_inr"],
            "paidOn": bill["paid_on"],
        })
    for items in bills_by_grower.values():
        items.sort(key=lambda item: item["cycle"], reverse=True)

    @app.get("/health")
    def health():
        return "ok", 200, {"Content-Type": "text/plain; charset=utf-8"}

    @app.get("/growers/<code>/bills")
    def get_bills(code):
        phone = request.headers.get("X-Phone", "").strip()
        if not phone:
            return jsonify(error="X-Phone header is required"), 401
        if code not in growers:
            return jsonify(error="Grower not found"), 404

        person_rows = [row for row in access if row["phone"] == phone]
        authorized = False
        for row in person_rows:
            role, assigned = row["role"], row["for_grower_or_centre"]
            if role == "grower" and assigned == code:
                authorized = True
            elif role == "helper" and assigned == code:
                end_date = row["valid_until"]
                if end_date and today <= date.fromisoformat(end_date):
                    authorized = True
        if not authorized:
            return jsonify(error="You do not have access to these bills"), 403
        return jsonify(bills_by_grower.get(code, [])), 200

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
