
import pytest

from pydantic import ValidationError

from apps.common.llm.schemas import (
    AnswerFeedback,
    TokenUsage,
)


@pytest.fixture
def valid_feedback():
    return {
        "score": 8,
        "feedback": "Good conceptual understanding.",
        "strengths": ["Correct explanation"],
        "improvements": ["Add practical examples"],
    }


def test_valid_feedback(valid_feedback):

    result = AnswerFeedback.model_validate(
        valid_feedback
    )

    assert result.score == 8
    assert len(result.strengths) == 1


@pytest.mark.parametrize("score", [-1, 11, 15])
def test_invalid_score(valid_feedback, score):

    valid_feedback["score"] = score

    with pytest.raises(ValidationError):
        AnswerFeedback.model_validate(
            valid_feedback
        )


def test_incorrect_score_type(valid_feedback):

    valid_feedback["score"] = "8"

    with pytest.raises(ValidationError):
        AnswerFeedback.model_validate(
            valid_feedback
        )


def test_missing_required_field(valid_feedback):

    valid_feedback.pop("feedback")

    with pytest.raises(ValidationError):
        AnswerFeedback.model_validate(
            valid_feedback
        )


def test_unexpected_field(valid_feedback):

    valid_feedback["unexpected"] = True

    with pytest.raises(ValidationError):
        AnswerFeedback.model_validate(
            valid_feedback
        )


def test_empty_feedback(valid_feedback):

    valid_feedback["feedback"] = "   "

    with pytest.raises(ValidationError):
        AnswerFeedback.model_validate(
            valid_feedback
        )


def test_json_round_trip(valid_feedback):

    original = AnswerFeedback.model_validate(
        valid_feedback
    )

    json_data = original.model_dump_json()

    restored = AnswerFeedback.model_validate_json(
        json_data
    )

    assert restored == original


def test_unknown_token_usage():

    usage = TokenUsage()

    assert usage.prompt_tokens is None
    assert usage.completion_tokens is None
    assert usage.total_tokens is None


def test_negative_token_usage():

    with pytest.raises(ValidationError):
        TokenUsage(prompt_tokens=-1)
