import src.app as app_module


def test_signup_adds_new_normalized_participant(client):
    # Arrange
    activity_name = "Chess Club"
    email = "  NEWSTUDENT@Mergington.edu  "
    expected_email = "newstudent@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json()["message"] == f"Signed up {expected_email} for {activity_name}"
    assert expected_email in app_module.activities[activity_name]["participants"]


def test_signup_duplicate_returns_friendly_message_without_duplication(client):
    # Arrange
    activity_name = "Chess Club"
    email = "michael@mergington.edu"

    # Act
    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert (
        response.json()["message"]
        == f"{email} is already registered for {activity_name}."
    )
    assert app_module.activities[activity_name]["participants"].count(email) == 1


def test_signup_returns_404_for_unknown_activity(client):
    # Arrange
    activity_name = "Unknown Club"

    # Act
    response = client.post(f"/activities/{activity_name}/signup", params={"email": "a@b.com"})

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_signup_returns_400_when_activity_is_full(client):
    # Arrange
    activity_name = "Full Test Club"
    app_module.activities[activity_name] = {
        "description": "Filled activity for test",
        "schedule": "Fridays, 4:00 PM - 5:00 PM",
        "max_participants": 1,
        "participants": ["full@mergington.edu"],
    }

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup", params={"email": "new@mergington.edu"}
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == f"{activity_name} is already full."


def test_signup_returns_422_when_email_is_missing(client):
    # Arrange
    activity_name = "Chess Club"

    # Act
    response = client.post(f"/activities/{activity_name}/signup")

    # Assert
    assert response.status_code == 422


def test_signup_then_duplicate_then_unregister_then_unregister_again(client):
    # Arrange
    activity_name = "Programming Class"
    email = "sequence@mergington.edu"

    # Act
    first_signup = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    duplicate_signup = client.post(
        f"/activities/{activity_name}/signup", params={"email": email}
    )
    first_unregister = client.delete(
        f"/activities/{activity_name}/participants", params={"email": email}
    )
    second_unregister = client.delete(
        f"/activities/{activity_name}/participants", params={"email": email}
    )

    # Assert
    assert first_signup.status_code == 200
    assert (
        duplicate_signup.json()["message"]
        == f"{email} is already registered for {activity_name}."
    )
    assert first_unregister.status_code == 200
    assert second_unregister.status_code == 404
    assert second_unregister.json()["detail"] == "Participant not found in this activity"
