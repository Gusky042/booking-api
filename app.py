import sqlite3
import os
from flask import Flask, jsonify, request
from dotenv import load_dotenv

load_dotenv()

from bookings import validate_booking
from bookings_db import create_table, add_booking, list_bookings, cancel_booking, update_booking

# DB_FILE = "bookings.db"

app = Flask(__name__)
app.config["ADMIN_KEY"] = os.environ.get("ADMIN_KEY")
app.config["DB_FILE"] = os.environ.get("DB_FILE", "bookings.db")

def is_admin():
    expected = app.config["ADMIN_KEY"]
    given = request.headers.get("X-Admin-Key")
    return expected is not None and given == expected


def get_conn():
    conn = sqlite3.connect(app.config["DB_FILE"])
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
    data = request.get_json(silent=True) 
    if not isinstance(data, dict):
        return jsonify({"error": "Send one booking as a JSON object."}), 400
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


@app.route("/bookings/<date>/<time>", methods=["DELETE"])
def delete_booking(date, time):
    if not is_admin():
        return jsonify({"error": "Admin key required."}), 401
    conn = get_conn()
    deleted = cancel_booking(conn, date, time)
    conn.close()

    if deleted:
        return jsonify({"message": "Deleted successfully"}), 200
    
    return jsonify({"error": "No booking found at that date and time"}), 404


@app.route("/bookings/<date>/<time>", methods=["PUT"])
def put_booking(date, time):
    if not is_admin():
        return jsonify({"error": "Admin key required."}), 401
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Send one booking as a JSON object."}), 400

    name = data.get("name", "")
    service = data.get("service", "")

    problems = validate_booking(name, service, date, time)
    if problems:
        return jsonify({"errors": problems}), 400

    conn = get_conn()
    updated = update_booking(conn, date, time, name, service)
    conn.close()

    if not updated:
        return jsonify({"error": "No booking found at that date and time"}), 404

    booking = {"name": name, "service": service, "date": date, "time": time}
    return jsonify(booking), 200


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG") == "1"
    host = os.environ.get("HOST", "127.0.0.1")
    app.run(host=host, debug=debug)