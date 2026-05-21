from botocore.exceptions import ClientError

from deps_gen_ai.common import LLMResponse

__all__ = ["handle_aws_bedrock_specific_errors"]

_aws_error_code_to_message: dict[str, str] = {
    "UnrecognizedClientException": "Amazon credentials are not valid, possibly expired. Contact support for assistance.",
}


def handle_aws_bedrock_specific_errors(error: Exception) -> LLMResponse:
    error_message: str | None = None

    if isinstance(error, ClientError):
        error_code, aws_raw_error_message = error.response["Error"]["Code"], error.response["Error"]["Message"]
        error_message = _aws_error_code_to_message.get(error_code, aws_raw_error_message)

    if error_message is not None:
        return LLMResponse(content=error_message, success=False)

    raise error
