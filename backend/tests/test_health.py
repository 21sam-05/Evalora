from unittest.mock import patch

import pytest
from django.db import DatabaseError
from rest_framework.test import APIClient


@pytest.mark.django_db
def test_health_check_success() -> None:
    client = APIClient()

    response = client.get("/api/v1/health/")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "database": "connected",
    }


@pytest.mark.django_db
def test_health_check_database_failure() -> None:
    client = APIClient()

    with patch(
        "apps.common.views.connection.cursor",
        side_effect=DatabaseError("Database unavailable"),
    ):
        response = client.get("/api/v1/health/")

    assert response.status_code == 503

    assert response.json() == {
        "status": "unhealthy",
        "database": "unavailable",
    }


@pytest.mark.django_db
def test_health_check_rejects_post() -> None:
    client = APIClient()

    response = client.post("/api/v1/health/")

    assert response.status_code == 405