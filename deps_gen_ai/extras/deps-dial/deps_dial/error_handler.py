from deps_dial.exceptions import ClientError
from openai import APIError, AuthenticationError

from deps_gen_ai.common import ErrorMessages, LLMResponse

__all__ = ["handle_dial_specific_errors"]


def handle_dial_specific_errors(error: Exception) -> LLMResponse:
    error_message: str | None = None

    if isinstance(error, ClientError):
        error_message = error.display_message
    elif isinstance(error, AuthenticationError):
        error_message = ErrorMessages.AUTH_ERROR
    elif isinstance(error, APIError):
        error_message = error.message

    if error_message is not None:
        return LLMResponse(content=error_message, success=False)

    raise error
