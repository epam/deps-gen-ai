import pytest

from deps_gen_ai.common.error_handler import (
    ErrorMessages,
    form_message_from_exception,
    response_from_error,
)
from deps_gen_ai.exceptions import *


@response_from_error(form_response_by=form_message_from_exception)
def _raise(ex: Exception):
    raise ex


@pytest.mark.parametrize(
    "exception,expected_message",
    [
        (NoDocumentLayout(), ErrorMessages.LAYOUT_NOT_FOUND),
        (PageExtractionUnsupported(), ErrorMessages.PAGE_EXTRACTION_NOT_SUPPORTED),
        (UnsupportedDocumentFormat(), ErrorMessages.DOCUMENT_FORMAT_NOT_SUPPORTED),
        (InvalidUserAction(), ErrorMessages.INVALID_USER_ACTION),
        (ContentLoadingFailed(), ErrorMessages.CONTENT_LOADING_FAILED),
        (ModelNotFound("model"), ErrorMessages.MODEL_NOT_FOUND),
        (ProviderNotFound("provider"), ErrorMessages.PROVIDER_NOT_FOUND),
        (UnsupportedContextType, ErrorMessages.UNSUPPORTED_CONTEXT_TYPE),
        (Exception(), ErrorMessages.BASE_MESSAGE),
    ],
)
def test_error_handling(exception: Exception, expected_message: str) -> None:
    assert _raise(exception).content == expected_message
