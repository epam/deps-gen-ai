import json
from typing import Type

from deps_gen_ai.exceptions import (
    ContentLoadingFailed,
    GroupedInsightsRetrievalArrayError,
    GroupedInsightsRetrievalError,
    InvalidUserAction,
    ModelNotFound,
    NoDocumentLayout,
    PageExtractionUnsupported,
    ProviderNotFound,
    UnsupportedContextType,
    UnsupportedDocumentFormat,
)

from ..llm_response import LLMResponse
from .messages import ErrorMessages

__all__ = ["form_message_from_exception"]

_error_types_mapping: dict[Type[Exception], str] = {
    NoDocumentLayout: ErrorMessages.LAYOUT_NOT_FOUND,
    PageExtractionUnsupported: ErrorMessages.PAGE_EXTRACTION_NOT_SUPPORTED,
    UnsupportedDocumentFormat: ErrorMessages.DOCUMENT_FORMAT_NOT_SUPPORTED,
    InvalidUserAction: ErrorMessages.INVALID_USER_ACTION,
    ContentLoadingFailed: ErrorMessages.CONTENT_LOADING_FAILED,
    ModelNotFound: ErrorMessages.MODEL_NOT_FOUND,
    ProviderNotFound: ErrorMessages.PROVIDER_NOT_FOUND,
    json.JSONDecodeError: ErrorMessages.JSON_DECODE_ERROR,
    GroupedInsightsRetrievalArrayError: ErrorMessages.GROUPED_RESPONSE_AS_ARRAY_ERROR,
    GroupedInsightsRetrievalError: ErrorMessages.GROUPED_RESPONSE_INVALID,
    UnsupportedContextType: ErrorMessages.UNSUPPORTED_CONTEXT_TYPE,
}


def form_message_from_exception(error: Exception) -> LLMResponse:
    error_message = _error_types_mapping.get(type(error), ErrorMessages.BASE_MESSAGE)

    return LLMResponse(content=error_message, success=False)
