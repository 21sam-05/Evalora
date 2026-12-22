
import time
import httpx

from google.genai import errors
from typing import TypeVar

from django.conf import settings
from google import genai
from google.genai import types
from pydantic import ValidationError

from .exceptions import (
    LLMConfigurationError,
    LLMResponseValidationError,
    LLMProviderError,
    LLMRetryableError,
    LLMRateLimitError,
    LLMTimeoutError,
)

from .schemas import (
    LLMOutputSchema,
    LLMResult,
    LLMMetadata,
    TokenUsage,
)

from tenacity import (
    Retrying,
    stop_after_attempt,
    wait_random_exponential,
    retry_if_exception_type,
)

T = TypeVar("T", bound=LLMOutputSchema)


class GeminiClient:
    """
    Reusable client for structured Gemini responses.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        client: genai.Client | None = None,
    ):

        self.api_key = (
            api_key
            if api_key is not None
            else settings.GEMINI_API_KEY
        )

        self.model = (
            model
            if model is not None
            else settings.GEMINI_MODEL
        )

        self.temperature = settings.LLM_TEMPERATURE
        self.max_output_tokens = settings.LLM_MAX_OUTPUT_TOKENS
        self.max_retries = settings.LLM_MAX_RETRIES
        self.timeout_ms = (
            settings.LLM_TIMEOUT_SECONDS * 1000
        )

         
        self.max_retries = settings.LLM_MAX_RETRIES

        if self.max_retries < 0:
            raise LLMConfigurationError(
            "Maximum retries cannot be negative."
        )

        if not self.model.strip():
            raise LLMConfigurationError(
                "Gemini model is not configured."
            )

        if client is not None:
            self.client = client

        else:
            if not self.api_key.strip():
                raise LLMConfigurationError(
                    "Gemini API key is not configured."
                )

            self.client = genai.Client(
            api_key=self.api_key,
            http_options=types.HttpOptions(
            timeout=self.timeout_ms,
            retry_options=types.HttpRetryOptions(
            attempts=1,
        ),
    ),
)
    def _call_provider(self, prompt, config):

        try:
            return self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )

        except errors.APIError as exc:

            status_code = exc.code

            if status_code == 429:
                raise LLMRateLimitError(
                "Gemini rate limit exceeded."
            ) from exc

            if status_code in (408, 504):
                raise LLMTimeoutError(
                "Gemini request timed out."
            ) from exc

            if status_code in (500, 502, 503):
                raise LLMRetryableError(
                "Gemini is temporarily unavailable."
            ) from exc

            raise LLMProviderError(
            f"Gemini request failed: {status_code}"
            ) from exc

        except httpx.TimeoutException as exc:
            raise LLMTimeoutError(
            "Gemini network request timed out."
        ) from exc

        except httpx.NetworkError as exc:
            raise LLMRetryableError(
            "Network communication failed."
        ) from exc

    def _call_with_retry(self, prompt, config):

        retry = Retrying(
        stop=stop_after_attempt(
            self.max_retries + 1
        ),

        wait=wait_random_exponential(
            multiplier=1,
            max=8,
        ),

        retry=retry_if_exception_type(
            LLMRetryableError
        ),

        reraise=True,
    )

        response = retry(
            self._call_provider,
            prompt,
            config,
    )

        attempts = retry.statistics["attempt_number"]

        return response, attempts
    
    def generate_structured(
        self,
        prompt: str,
        schema: type[T],
        system_instruction: str | None = None,
    ) -> LLMResult[T]:

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        config = types.GenerateContentConfig(
        temperature=self.temperature,
        max_output_tokens=self.max_output_tokens,
        response_mime_type="application/json",
        response_json_schema=schema.model_json_schema(),
        system_instruction=system_instruction,
        )

        start_time = time.perf_counter()

        response, attempts = self._call_with_retry(
            prompt,
            config,
        )

        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000

        if not response.text:
            raise LLMResponseValidationError(
                "Gemini returned an empty response."
            )

        try:
            validated_data = schema.model_validate_json(
                response.text
            )

        except ValidationError as exc:
            raise LLMResponseValidationError(
                "Gemini response failed schema validation."
            ) from exc

        usage = self._extract_usage(response)

        metadata = LLMMetadata(
            model=self.model,
            latency_ms=round(latency_ms, 2),
            usage=usage,
            attempts=attempts,
        )

        return LLMResult[schema](
            data=validated_data,
            metadata=metadata,
        )

    @staticmethod
    def _extract_usage(
        response: types.GenerateContentResponse,
    ) -> TokenUsage:

        usage = response.usage_metadata

        if usage is None:
            return TokenUsage()

        return TokenUsage(
            prompt_tokens=usage.prompt_token_count,
            completion_tokens=usage.candidates_token_count,
            total_tokens=usage.total_token_count,
        )
