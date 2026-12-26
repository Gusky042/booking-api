# Salon Booking API

This is a small REST API for salon bookings,
built with Flask and SQLite. It grew out of my Booking Manager project. Clients send HTTP requests to the server, and the server saves the bookings in the database.

## Endpoints

| Method | Path | What it does | Success | Errors |
|---|---|---|---|---|
| GET | `/bookings` | all bookings, sorted by date and time. | 200 | none |
| POST | `/bookings` | it validates a new booking and saves it. | 201 | 400: if the body isn't one booking, or the details are invalid, 409: if the slot is taken |
| DELETE | `/bookings/<date>/<time>` | it removes existing booking from the database | 200 | 404: if there's no booking at that slot |
| PUT | `/bookings/<date>/<time>` | it updates existing booking, only its name and service | 200 | 400: If the details are not valid and when the body isn't one booking, 404: when no booking is found at that date and time |

## Example
```python
import requests

URL = "http://127.0.0.1:5000/bookings"

new = {"name": "Dera", "service": "Polish", "date": "2026-12-28", "time": "14:00"}
r = requests.post(URL, json=new)
print(r.status_code, r.json())
```

```text
201 {'date': '2026-12-28', 'name': 'Dera', 'service': 'Polish', 'time': '14:00'}
```

## How to Run It

Install Flask and pytest for the tests, then start the server.
It runs on "http://127.0.0.1:5000".

```bash
python -m pip install flask pytest
python app.py
```

## How to Run the Tests

To run the test, type `python -m pytest -v` in the terminal
you should see '12 passed'

The test client calls the app's routes directly inside Python, so there's no network and no server to start.

## Design Decisions

- **The slot is the identity:** The date and time make every booking unique. The date and time go in the DELETE path and PUT path, so the request names exactly which booking to remove or update.
- **Validate before saving:** A booking passes through validation before it is added: to maintain clarity and to avoid bad booking in the database
- **Reusing tested code:** validate_booking and bookings_db came from Project 1. This grew out of my booking manager project.
- **Clear status codes:** The codes tell the client what went wrong and what to fix: 400 means fix your data, 404 means there's nothing there, 409 means pick another slot
- **A fresh database for every test:** tmp_path and app.config creates new folder for each new test and creates new database for each too
- **Never crash on bad input:** a test sent a list instead of one booking, the app crashed with 500, so I added an isinstance check, and now it answers 400.
- **Updating name and service:** PUT changes only the name and the service. The slot is the identity, so moving a booking means cancel plus a new booking.

## What I Would Add Next
- a GET /bookings/<date>/<time> for a single booking
- running the API in Docker

## Technologies Used

- Python
- SQL
- Pytest
- Flask
- sqlite3

## Author

Chiagozie