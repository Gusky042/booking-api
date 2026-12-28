# Salon Booking API
![Tests](https://github.com/Gusky042/booking-api/actions/workflows/tests.yml/badge.svg)


This is a small REST API for salon bookings,
built with Flask and SQLite. It grew out of my Booking Manager project. Clients send HTTP requests to the server, and the server saves the bookings in the database. It runs in Docker, and its tests run automatically on GitHub Actions.

## Endpoints

| Method | Path | What it does | Success | Errors |
|---|---|---|---|---|
| GET | `/bookings` | all bookings, sorted by date and time. | 200 | none |
| POST | `/bookings` | it validates a new booking and saves it. | 201 | 400: if the body isn't one booking, or the details are invalid, 409: if the slot is taken |
| DELETE | `/bookings/<date>/<time>` | removes an existing booking (needs the admin key) | 200 | 401: no key or a wrong key, 404: no booking at that slot |
| PUT | `/bookings/<date>/<time>` | it updates existing booking, only its name and service (needs the admin key) | 200 | 401: no key or a wrong key, 400: If the details are not valid and when the body isn't one booking, 404: when no booking is found at that date and time |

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
To cancel a booking, send the admin key in the `X-Admin-Key` header:

```python
KEY = {"X-Admin-Key": "choose-your-own-secret"}
r = requests.delete(f"{URL}/2026-12-28/14:00", headers=KEY)
print(r.status_code, r.json())
```

```text
200 {'message': 'Deleted successfully'}
```


## How to Run It
1. Install the libraries (including pytest, for the tests):

```bash
python -m pip install -r requirements.txt
```
2. Set the admin key. DELETE and PUT need it. Choose your own secret value; this one is only a placeholder:
On Windows (PowerShell):
```bash
$env:ADMIN_KEY = "choose-your-own-secret"
```
For Linux/MacOS:
```bash
export ADMIN_KEY="choose-your-own-secret"
```
If no key is set, DELETE and PUT refuse every request (they fail closed).

3. Start the server. It runs on http://127.0.0.1:5000.

```bash
python app.py
```


## How to Run the Tests

To run the tests, type `python -m pytest -v` in the terminal
you should see '16 passed'

The test client calls the app's routes directly inside Python, so there's no network and no server to start.

The tests also run automatically on GitHub Actions every time code is pushed.
The badge at the top of this README shows the latest result.

## Run with Docker

 With Docker, you don't need to install Python or the libraries yourself;
everything is inside the image.

1. First, build the image.

```bash
docker build -t booking-api .
```

2. Create a volume so bookings survive when the container is replaced.

```bash
docker volume create salon-data
```

3. This runs the API in the background, with your own admin key,
on port 5000 of your computer only.

```bash
docker run -d --name salon \
  -p 127.0.0.1:5000:5000 \
  -e ADMIN_KEY=your-own-secret \
  -v salon-data:/app/data \
  booking-api
```

4. This gets the bookings or an empty list if no booking is saved

```bash
curl http://127.0.0.1:5000/bookings
```

5. See the running logs, stop the container.

```bash
docker logs salon
docker stop salon
```

## Design Decisions

- **The slot is the identity:** The date and time make every booking unique. The date and time go in the DELETE path and PUT path, so the request names exactly which booking to remove or update.
- **Validate before saving:** A booking passes through validation before it is added: to maintain clarity and to avoid bad booking in the database
- **Reusing tested code:** validate_booking and bookings_db came from Project 1. This grew out of my booking manager project.
- **Clear status codes:** The codes tell the client what went wrong and what to fix: 400 means fix your data, 401 means send a valid admin key. 404 means there's nothing there, 409 means pick another slot
- **A fresh database for every test:** tmp_path and app.config creates new folder for each new test and creates new database for each too
- **Never crash on bad input:** a test sent a list instead of one booking, the app crashed with 500, so I added an isinstance check, and now it answers 400.
- **Updating name and service:** PUT changes only the name and the service. The slot is the identity, so moving a booking means cancel plus a new booking.
- **Admin key in a header:** the key is sent in the X-Admin-Key header, not in the URL, because URLs get saved in server logs and browser history.
- **Key from an environment variable:** the server reads ADMIN_KEY from the environment, so the real key is never written in the code or pushed to GitHub.
- **Fails closed:** if no key is set on the server, DELETE and PUT refuse everyone, instead of letting everyone in.
- **Data in a volume:** Due to the continous replacement of container, data are stored in a volume; a storage outside the container connected to a folder inside it.
- **CI on every push:** Anytime anyone pushes the code, the machine automatically builds and tests it.
- **.dockerignore:** This file works like .gitignore. it protects the data and secrets from the image.
- **The host is a setting:** 127.0.0.1 on a laptop (safe), and 0.0.0.0 only in the container.
- **Secrets with -e, never in the Dockerfile:** Anything in the Dockerfile is baked into the image, where anyone can read it.

## Project Status
Working: all four routes, 16 tests running on every push, and it runs in Docker with its data in a volume. It runs locally and is not deployed yet.

## What I Would Add Next
- a GET /bookings/<date>/<time> for a single booking
- deploying it to a cloud server
- using PostgreSQL instead of SQLite

## Technologies Used

- Python
- SQL
- Pytest
- Flask
- sqlite3
- Linux
- Docker
- GitHub Actions (CI)


## Author

Chiagozie