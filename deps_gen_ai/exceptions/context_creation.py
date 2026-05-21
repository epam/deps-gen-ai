from .base import BaseGenAIError

__all__ = [
    "UnsupportedDocumentFormat",
    "ContextCreationError",
    "ContentLoadingFailed",
    "InvalidUserAction",
    "InvalidPageSpan",
    "NoDocumentLayout",
    "PageExtractionUnsupported",
    "UnsupportedContextType",
]


class ContextCreationError(BaseGenAIError):
    code = "context_creation_error"


class ContentLoadingFailed(ContextCreationError):
    code = "content_load_failed"


class NoDocumentLayout(ContentLoadingFailed):
    code = "no_document_layout"


class InvalidUserAction(ContextCreationError):
    code = "invalid_user_action"


class UnsupportedDocumentFormat(InvalidUserAction):
    code = "invalid_document_format"


class PageExtractionUnsupported(UnsupportedDocumentFormat):
    code = "page_extraction_unsupported"


class InvalidPageSpan(InvalidUserAction):
    code = "invalid_page_span"


class UnsupportedContextType(InvalidUserAction):
    code = "unsupported_context_type"
