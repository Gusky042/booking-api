import sqlite3

from flask import Flask, jsonify, request

from bookings import validate_booking
from bookings_db import create_table, add_booking, list_bookings

DB_FILE = "bookings.db"

app = Flask(__name__)


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    create_table(conn)
    return conn


@app.route("/bookings", methods=["GET"])
def get_bookings():
    conn = get_conn()
    bookings = list_bookings(conn)
    conn.close()
    return jsonify(bookings), 200


@app.route("/bookings", methods=["POST"])
def post_booking():
    data = request.get_json(silent=True) or {}
    name = data.get("name", "")
    service = data.get("service", "")
    date = data.get("date", "")
    time = data.get("time", "")

    problems = validate_booking(name, service, date, time)
    if problems:
        return jsonify({"errors": problems}), 400

    conn = get_conn()
    added = add_booking(conn, name, service, date, time)
    conn.close()

    if not added:
        return jsonify({"error": "That slot is already taken."}), 409

    booking = {"name": name, "service": service, "date": date, "time": time}
    return jsonify(booking), 201


if __name__ == "__main__":
    app.run(debug=True)