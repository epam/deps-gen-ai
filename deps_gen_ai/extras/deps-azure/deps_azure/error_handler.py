from openai import APIStatusError, AuthenticationError

from deps_gen_ai.common import ErrorMessages, LLMResponse

__all__ = ["handle_azure_openai_specific_errors"]


def handle_azure_openai_specific_errors(error: Exception) -> LLMResponse:
    error_message: str | None = None

    if isinstance(error, AuthenticationError):
        error_message = ErrorMessages.AUTH_ERROR
    if isinstance(error, APIStatusError):
        error_message = error.message

    if error_message is not None:
        return LLMResponse(content=error_message, success=False)

    raise error
