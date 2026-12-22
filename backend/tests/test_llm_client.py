from unittest.mock import Mock
import pytest
import httpx

from apps.common.llm.exceptions import (
    LLMTimeoutError,
    LLMResponseValidationError,
    LLMProviderError,
)

from google.genai import errors
from apps.common.llm.client import GeminiClient
from apps.common.llm.schemas import AnswerFeedback

@pytest.fixture
def mock_response():

    response = Mock()

    response.text = """
    {
        "score": 8,
        "feedback": "Good understanding.",
        "strengths": ["Correct explanation"],
        "improvements": ["Add examples"]
    }
    """

    response.usage_metadata = None

    return response

def test_generate_structured_success():

    mock_client = Mock()
    mock_response = Mock()

    mock_response.text = """
    {
        "score": 8,
        "feedback": "Good understanding.",
        "strengths": ["Correct explanation"],
        "improvements": ["Add examples"]
    }
    """

    mock_response.usage_metadata = None

    mock_client.models.generate_content.return_value = (
        mock_response
    )

    service = GeminiClient(client=mock_client)

    result = service.generate_structured(
        prompt="Evaluate this answer",
        schema=AnswerFeedback,
    )

    assert result.data.score == 8
    assert result.metadata.attempts == 1

    mock_client.models.generate_content.assert_called_once()

def test_retry_after_timeout(mock_response):

    mock_client = Mock()

    mock_client.models.generate_content.side_effect = [
        httpx.ReadTimeout("Request timed out"),
        mock_response,
    ]

    service = GeminiClient(client=mock_client)

    result = service.generate_structured(
        prompt="Evaluate this answer",
        schema=AnswerFeedback,
    )

    assert result.data.score == 8

    assert result.metadata.attempts == 2

    assert (
        mock_client.models.generate_content.call_count
        == 2
    )

def test_retry_exhaustion():

    mock_client = Mock()

    mock_client.models.generate_content.side_effect = (
        httpx.ReadTimeout("Request timed out")
    )

    service = GeminiClient(client=mock_client)

    service.max_retries = 1

    with pytest.raises(LLMTimeoutError):

        service.generate_structured(
            prompt="Evaluate this answer",
            schema=AnswerFeedback,
        )

    assert (
        mock_client.models.generate_content.call_count
        == 2
    )