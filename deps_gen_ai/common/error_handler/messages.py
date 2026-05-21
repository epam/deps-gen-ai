__all__ = ["ErrorMessages"]


class ErrorMessages:
    LAYOUT_NOT_FOUND = "This document doesn't have Layout - you can't use text-based model with it."
    CONTENT_LOADING_FAILED = "Failed to load document. Please try again."

    PAGE_EXTRACTION_NOT_SUPPORTED = (
        "I can't extract pages from this document. Seems like this document format is not supported for this operation."
    )
    DOCUMENT_FORMAT_NOT_SUPPORTED = (
        "Sorry, but I can't process this request. Current document has unsupported format for this operation."
    )

    INVALID_USER_ACTION = (
        "Sorry, but I can't process this request. It seems like you're trying to do something wrong. "
        "In case you sure in your actions, please contact support."
    )

    MODEL_NOT_FOUND = "Sorry, but it seems selected model was deleted from the system. Please try another one."
    PROVIDER_NOT_FOUND = "Sorry, but you chose unsupported LLM Provider. Please select another provider."

    AUTH_ERROR = "Can't authenticate with the provider. Please check your credentials."

    JSON_DECODE_ERROR = (
        "Fields group extraction failed. LLM responded in a wrong format or with an error. "
        "To get more details, please contact support."
    )

    GROUPED_RESPONSE_INVALID = (
        "Failed to interpret response as grouped insights. Model responded with an invalid JSON. "
        "Please contact support."
    )

    GROUPED_RESPONSE_AS_ARRAY_ERROR = (
        "Failed to interpret response as grouped insights. Model responded with Array `[]` instead of Object `{}`. "
        "And we couldn't match it with requested fields. Please contact support."
    )

    UNSUPPORTED_CONTEXT_TYPE = (
        "Can't load context using passed context reference. Maybe you're trying to recognize file using layout model. "
        "Make sure you use appropriate model for referencing passed context type."
    )

    BASE_MESSAGE = "We're sorry, something went wrong. If problem persists, please contact support."
