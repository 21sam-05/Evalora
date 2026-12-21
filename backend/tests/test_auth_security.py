
from datetime import timedelta

import pytest

from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import (
    AccessToken,
    RefreshToken,
)


User = get_user_model()

pytestmark = pytest.mark.django_db

BASE_URL = "/api/v1/auth/"


def test_refresh_token_rotation(api_client, tokens):

    response = api_client.post(
        f"{BASE_URL}refresh/",
        {"refresh": tokens["refresh"]},
        format="json",
    )

    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data

    assert response.data["refresh"] != tokens["refresh"]


def test_rotated_refresh_token_cannot_be_reused(
    api_client, tokens
):

    payload = {"refresh": tokens["refresh"]}

    first_response = api_client.post(
        f"{BASE_URL}refresh/",
        payload,
        format="json",
    )

    assert first_response.status_code == 200

    second_response = api_client.post(
        f"{BASE_URL}refresh/",
        payload,
        format="json",
    )

    assert second_response.status_code == 401


def test_logout_revokes_refresh_token(
    authenticated_client, tokens
):

    response = authenticated_client.post(
        f"{BASE_URL}logout/",
        {"refresh": tokens["refresh"]},
        format="json",
    )

    assert response.status_code == 204

    authenticated_client.credentials()

    response = authenticated_client.post(
        f"{BASE_URL}refresh/",
        {"refresh": tokens["refresh"]},
        format="json",
    )

    assert response.status_code == 401


def test_logout_rejects_another_users_token(
    authenticated_client
):

    another_user = User.objects.create_user(
        username="anotheruser",
        password="AnotherPassword@2026",
    )

    another_refresh = str(
        RefreshToken.for_user(another_user)
    )

    response = authenticated_client.post(
        f"{BASE_URL}logout/",
        {"refresh": another_refresh},
        format="json",
    )

    assert response.status_code == 400

    authenticated_client.credentials()

    response = authenticated_client.post(
        f"{BASE_URL}refresh/",
        {"refresh": another_refresh},
        format="json",
    )

    assert response.status_code == 200


def test_expired_access_token(api_client, user):

    token = AccessToken.for_user(user)

    token.set_exp(
        lifetime=timedelta(minutes=-1)
    )

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {str(token)}"
    )

    response = api_client.get(
        f"{BASE_URL}me/"
    )

    assert response.status_code == 401


def test_invalid_access_token(api_client):

    api_client.credentials(
        HTTP_AUTHORIZATION="Bearer invalid-token"
    )

    response = api_client.get(
        f"{BASE_URL}me/"
    )

    assert response.status_code == 401


def test_refresh_token_cannot_access_protected_api(
    api_client, tokens
):

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {tokens['refresh']}"
    )

    response = api_client.get(
        f"{BASE_URL}me/"
    )

    assert response.status_code == 401


def test_unauthenticated_logout(api_client, tokens):

    response = api_client.post(
        f"{BASE_URL}logout/",
        {"refresh": tokens["refresh"]},
        format="json",
    )

    assert response.status_code == 401

def test_logout_rejects_invalid_refresh_token(
    authenticated_client
):
    response = authenticated_client.post(
        f"{BASE_URL}logout/",
        {"refresh": "invalid-refresh-token"},
        format="json",
    )

    assert response.status_code == 400
    assert "refresh" in response.data