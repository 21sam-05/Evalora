
import pytest

from django.contrib.auth import get_user_model


User = get_user_model()

pytestmark = pytest.mark.django_db

BASE_URL = "/api/v1/auth/"


def test_register_success(api_client):

    payload = {
        "username": "newuser",
        "email": "newuser@example.com",
        "password": "StrongPassword@2026",
        "confirm_password": "StrongPassword@2026",
    }

    response = api_client.post(
        f"{BASE_URL}register/",
        payload,
        format="json",
    )

    assert response.status_code == 201

    user = User.objects.get(username="newuser")

    assert user.check_password(payload["password"])
    assert "password" not in response.data
    assert "confirm_password" not in response.data


def test_duplicate_username(api_client, user):

    response = api_client.post(
        f"{BASE_URL}register/",
        {
            "username": user.username,
            "email": "different@example.com",
            "password": "StrongPassword@2026",
            "confirm_password": "StrongPassword@2026",
        },
        format="json",
    )

    assert response.status_code == 400
    assert "username" in response.data


def test_duplicate_email(api_client, user):

    response = api_client.post(
        f"{BASE_URL}register/",
        {
            "username": "differentuser",
            "email": user.email.upper(),
            "password": "StrongPassword@2026",
            "confirm_password": "StrongPassword@2026",
        },
        format="json",
    )

    assert response.status_code == 400
    assert "email" in response.data


def test_password_mismatch(api_client):

    response = api_client.post(
        f"{BASE_URL}register/",
        {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "StrongPassword@2026",
            "confirm_password": "DifferentPassword@2026",
        },
        format="json",
    )

    assert response.status_code == 400
    assert "confirm_password" in response.data
    assert not User.objects.filter(
        username="newuser"
    ).exists()


def test_weak_password(api_client):

    response = api_client.post(
        f"{BASE_URL}register/",
        {
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "12345678",
            "confirm_password": "12345678",
        },
        format="json",
    )

    assert response.status_code == 400
    assert "password" in response.data


def test_login_success(api_client, user):

    response = api_client.post(
        f"{BASE_URL}login/",
        {
            "username": user.username,
            "password": "SecureTest@2026",
        },
        format="json",
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data


def test_login_invalid_password(api_client, user):

    response = api_client.post(
        f"{BASE_URL}login/",
        {
            "username": user.username,
            "password": "WrongPassword",
        },
        format="json",
    )

    assert response.status_code == 401


def test_authenticated_profile(authenticated_client, user):

    response = authenticated_client.get(
        f"{BASE_URL}me/"
    )

    assert response.status_code == 200
    assert response.data["id"] == user.pk
    assert response.data["username"] == user.username
    assert response.data["email"] == user.email
    assert "password" not in response.data


def test_unauthenticated_profile(api_client):

    response = api_client.get(
        f"{BASE_URL}me/"
    )

    assert response.status_code == 401
