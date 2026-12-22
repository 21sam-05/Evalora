
from pydantic import BaseModel, ConfigDict, Field
from typing import Generic, TypeVar


class LLMOutputSchema(BaseModel):
    """
    Base schema for structured LLM responses.
    """

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        str_strip_whitespace=True,
    )


class AnswerFeedback(LLMOutputSchema):
    """
    Initial answer feedback schema.

    Used to verify structured LLM generation before
    implementing the full rubric-based evaluator.
    """

    score: int = Field(
        ge=0,
        le=10,
        description="Overall answer score from 0 to 10.",
    )

    feedback: str = Field(
        min_length=1,
        max_length=2000,
        description="Overall assessment of the answer.",
    )

    strengths: list[str] = Field(
        max_length=5,
        description="Correct aspects of the answer.",
    )

    improvements: list[str] = Field(
        max_length=5,
        description="Areas where the answer can improve.",
    )


class TokenUsage(BaseModel):
    """
    Token consumption reported by the LLM provider.
    """

    prompt_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    completion_tokens: int | None = Field(
        default=None,
        ge=0,
    )

    total_tokens: int | None = Field(
        default=None,
        ge=0,
    )


class LLMMetadata(BaseModel):
    """
    Operational metadata for an LLM request.
    """

    model: str

    latency_ms: float = Field(ge=0)

    usage: TokenUsage

    attempts: int = Field(
        default=1,
        ge=1,
    )

T = TypeVar("T", bound=LLMOutputSchema)


class LLMResult(BaseModel, Generic[T]):
    """
    Generic wrapper for validated LLM responses.
    """

    data: T
    metadata: LLMMetadata
