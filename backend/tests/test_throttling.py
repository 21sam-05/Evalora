import pytest

from django.core.cache import cache
from rest_framework.test import APIClient


@pytest.fixture(autouse=True)
def clear_throttle_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.mark.django_db
def test_login_rate_limit():

    client = APIClient()

    payload = {
        "username": "nonexistent_user",
        "password": "IncorrectPassword@123",
    }

    for _ in range(10):

        response = client.post(
            "/api/v1/auth/login/",
            payload,
            format="json",
        )

        assert response.status_code == 401

    response = client.post(
        "/api/v1/auth/login/",
        payload,
        format="json",
    )

    assert response.status_code == 429
    assert "Retry-After" in response.headers