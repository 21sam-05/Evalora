import pytest

from apps.questions.models import Question


@pytest.mark.django_db
def test_question_list(authenticated_client):

    Question.objects.create(
        text="What is JWT?",
        reference_answer="JSON Web Token.",
        topic="Backend",
        difficulty="easy",
        tags=["jwt", "security"],
    )

    response = authenticated_client.get(
        "/api/v1/questions/",
        {"topic": "Backend"},
    )

    assert response.status_code == 200
    assert len(response.data) == 1

    question = response.data[0]

    assert question["text"] == "What is JWT?"
    assert "reference_answer" not in question
    assert "embedding" not in question


@pytest.mark.django_db
def test_questions_require_authentication(api_client):

    response = api_client.get(
        "/api/v1/questions/"
    )

    assert response.status_code == 401