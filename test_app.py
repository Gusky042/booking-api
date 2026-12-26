import pytest

from app import app

GOOD = {"name": "Emeka", "service": "Nails", "date": "2026-12-27", "time": "11:00"}


@pytest.fixture
def client(tmp_path):
    app.config["DB_FILE"] = str(tmp_path / "test.db")
    app.config["ADMIN_KEY"] = "test-key"
    return app.test_client()


ADMIN = {"X-Admin-Key": "test-key"}


def test_list_starts_empty(client):
    r = client.get("/bookings")
    assert r.status_code == 200
    assert r.get_json() == []


def test_add_good_booking(client):
    r = client.post("/bookings", json=GOOD)
    assert r.status_code == 201
    assert r.get_json() == GOOD

    r = client.get("/bookings")
    assert r.get_json() == [GOOD]


def test_same_slot_twice(client):
    
    r1 = client.post("/bookings", json=GOOD)
    r2 = client.post("/bookings", json=GOOD)

    assert r1.status_code == 201
    assert r2.status_code == 409

    r = client.get("/bookings")
    assert len(r.get_json()) == 1


def test_bad_booking(client):
    bad = {"name": " ", "service": "Nails", "date": "Next Tuesday", "time": "11:00"}

    r = client.post("/bookings", json=bad)

    assert r.status_code == 400
    assert "Name cannot be empty." in r.get_json()["errors"]
    assert "Date must look like 2026-12-20." in r.get_json()["errors"]


def test_delete_booking(client):
    client.post("/bookings", json=GOOD) 

    r = client.delete("/bookings/2026-12-27/11:00", headers=ADMIN)

    assert r.status_code == 200
    r = client.get("/bookings")
    assert r.get_json() == []



def test_delete_missing_booking(client):
    r = client.delete("/bookings/2026-12-30/14:00", headers=ADMIN)

    assert r.status_code == 404
    assert r.get_json() == {"error": "No booking found at that date and time"}




def test_delete_one_of_two_keeps_the_other(client):
    ago = {"name": "Ago", "service": "Nails", "date": "2026-12-29", "time": "11:00"}
    ada = {"name": "Ada", "service": "Nails", "date": "2026-12-30", "time": "12:00"}

    client.post("/bookings", json=ago)                # arrange: two bookings
    client.post("/bookings", json=ada)

    r = client.delete("/bookings/2026-12-29/11:00", headers=ADMIN)   # act: delete only Ago's

    assert r.status_code == 200
    r = client.get("/bookings")
    assert r.get_json() == [ada]

def test_list_instead_of_one_booking_is_refused(client):
    r = client.post("/bookings", json=[GOOD, GOOD])

    assert r.status_code == 400
    r = client.get("/bookings")
    assert r.get_json() == []          # nothing was saved


def test_update_booking(client):
    client.post("/bookings", json=GOOD)

    changes = {"name": "Emeka", "service": "Pedicure"}
    r = client.put("/bookings/2026-12-27/11:00", json=changes, headers=ADMIN)

    assert r.status_code == 200
    r = client.get("/bookings")
    assert r.get_json()[0]["service"] == "Pedicure"


def test_update_missing_booking(client):

    changes = {"name": "Agozie", "service": "Gel"}
    r = client.put("/bookings/2026-12-30/09:00", json=changes, headers=ADMIN)

    assert r.status_code == 404
    assert r.get_json() == {"error": "No booking found at that date and time"}
    
    r = client.get("/bookings")
    assert r.get_json() == []
   
def test_update_with_bad_data(client):
    client.post("/bookings", json=GOOD)

    changes = {"name": " ", "service": "Pedicure"}
    r = client.put("/bookings/2026-12-27/11:00", json=changes, headers=ADMIN)

    assert r.status_code == 400
    r = client.get("/bookings")
    assert r.get_json()[0]["service"] == "Nails"

def test_update_keeps_other_bookings(client):
    ada = {"name": "Ada", "service": "Acrylic", "date": "2026-12-29", "time": "12:00"}
    emma = {"name": "Emma", "service": "Nail polish", "date": "2026-12-30", "time": "16:00"}

    r = client.post("/bookings", json=ada,)
    assert r.status_code == 201    


    r = client.post("/bookings", json=emma)
    assert r.status_code == 201   

    change_ada = {"name": "Ada", "service": "Gel"}
    r = client.put("/bookings/2026-12-29/12:00", json=change_ada, headers=ADMIN)

    assert r.status_code == 200

    r = client.get("/bookings")

    assert r.get_json()[0]["service"] == "Gel"
    assert r.get_json()[1]["service"] == "Nail polish"


def test_delete_without_key_is_refused(client):
    client.post("/bookings", json=GOOD)

    r = client.delete("/bookings/2026-12-27/11:00")

    assert r.status_code == 401

    r = client.get("/bookings")
    assert r.get_json()[0]["name"] == "Emeka"


def test_delete_with_wrong_key_is_refused(client):
    client.post("/bookings", json=GOOD)

    
    r = client.delete("/bookings/2026-12-27/11:00", headers={"X-Admin-Key": "wrong"})
    
    assert r.status_code == 401

    r = client.get("/bookings")
    assert r.get_json() == [GOOD]


def test_delete_with_right_key_works(client):
    r = client.post("/bookings", json=GOOD)

    assert r.status_code == 201
    
    r = client.delete("/bookings/2026-12-27/11:00", headers=ADMIN)
    assert r.status_code == 200

    r = client.get("/bookings")
    assert r.get_json() == []


def test_update_without_key_is_refused(client):
    r = client.post("/bookings", json=GOOD)
    assert r.status_code == 201

    changes = {"name": "Emeka ", "service": "Pedicure"}
    r = client.put("/bookings/2026-12-27/11:00", json=changes)

    assert r.status_code == 401

    r = client.get("/bookings")
    assert r.get_json() == [GOOD]