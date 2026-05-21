from google import genai

from deps_gen_ai.common import LLMResponse

__all__ = ["handle_google_specific_errors"]


def handle_google_specific_errors(error: Exception) -> LLMResponse:
    error_message: str | None = None

    if isinstance(error, genai.errors.ClientError):
        error_message = f"Google provider error occurred: `{error.message}`"

    if error_message is not None:
        return LLMResponse(content=error_message, success=False)

    raise error
