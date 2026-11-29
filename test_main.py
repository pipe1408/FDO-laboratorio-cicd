from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_read_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {"Hello": "World"}


def test_read_item():
    response = client.get("/items/42?q=search")

    assert response.status_code == 200
    assert response.json() == {"item_id": 42, "q": "search"}


def test_read_item_without_query():
    response = client.get("/items/7")

    assert response.status_code == 200
    assert response.json() == {"item_id": 7, "q": None}


def test_read_item_rejects_invalid_id():
    response = client.get("/items/not-an-int")

    assert response.status_code == 422


def test_trigger_sonar_alert_with_positive_value():
    response = client.get("/sonar-alert?value=5")

    assert response.status_code == 200
    assert response.json() == {"value": 5}


def test_trigger_sonar_alert_with_non_positive_value():
    response = client.get("/sonar-alert?value=-1")

    assert response.status_code == 200
    assert response.json() == {"value": 0}
