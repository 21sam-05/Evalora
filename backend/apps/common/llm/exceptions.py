

class LLMError(Exception):
    """Base exception for LLM failures."""


class LLMConfigurationError(LLMError):
    """Invalid LLM configuration."""


class LLMProviderError(LLMError):
    """Failure while communicating with the provider."""


class LLMRetryableError(LLMProviderError):
    """Temporary failure that can be retried."""


class LLMRateLimitError(LLMRetryableError):
    """Provider rate limit or quota exceeded."""


class LLMTimeoutError(LLMRetryableError):
    """Provider request timed out."""


class LLMResponseValidationError(LLMError):
    """Invalid structured LLM response."""