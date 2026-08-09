import copy
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient

from src import app as app_module

client = TestClient(app_module.app)


@pytest.fixture(autouse=True)
def reset_activities():
    """Arrange: snapshot module-level activities before each test and restore after."""
    original = copy.deepcopy(app_module.activities)
    yield
    app_module.activities.clear()
    app_module.activities.update(copy.deepcopy(original))


def test_root_redirect():
    # Arrange
    url = "/"

    # Act
    resp = client.get(url, follow_redirects=False)

    # Assert
    assert resp.status_code in (302, 307)
    assert resp.headers.get("location") == "/static/index.html"


def test_get_activities():
    # Arrange
    url = "/activities"
    expected_key = "Chess Club"

    # Act
    resp = client.get(url)

    # Assert
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, dict)
    assert expected_key in data


def test_signup_success():
    # Arrange
    activity_name = "Chess Club"
    name = quote(activity_name)
    email = "new_student@mergington.edu"

    # Act
    resp = client.post(f"/activities/{name}/signup", params={"email": email})

    # Assert
    assert resp.status_code == 200
    assert email in resp.json().get("message", "")
    assert email in app_module.activities[activity_name]["participants"]


def test_signup_duplicate():
    # Arrange
    activity_name = "Chess Club"
    name = quote(activity_name)
    email = "duplicate@mergington.edu"

    # Act
    resp1 = client.post(f"/activities/{name}/signup", params={"email": email})
    resp2 = client.post(f"/activities/{name}/signup", params={"email": email})

    # Assert
    assert resp1.status_code == 200
    assert resp2.status_code == 400


def test_signup_unknown_activity():
    # Arrange
    name = quote("Nonexistent Club")
    email = "a@b.com"

    # Act
    resp = client.post(f"/activities/{name}/signup", params={"email": email})

    # Assert
    assert resp.status_code == 404


def test_unregister_success():
    # Arrange
    activity_name = "Chess Club"
    name = quote(activity_name)
    email = "michael@mergington.edu"

    # Act
    resp = client.delete(f"/activities/{name}/participants", params={"email": email})

    # Assert
    assert resp.status_code == 200
    assert email not in app_module.activities[activity_name]["participants"]


def test_unregister_missing_participant():
    # Arrange
    name = quote("Chess Club")
    email = "notaperson@mergington.edu"

    # Act
    resp = client.delete(f"/activities/{name}/participants", params={"email": email})

    # Assert
    assert resp.status_code == 404


def test_unregister_unknown_activity():
    # Arrange
    name = quote("No Club")
    email = "x@y.com"

    # Act
    resp = client.delete(f"/activities/{name}/participants", params={"email": email})

    # Assert
    assert resp.status_code == 404
