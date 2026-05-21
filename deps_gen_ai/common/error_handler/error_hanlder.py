import logging
from typing import Callable, TypeVar

from ..llm_response import LLMResponse

__all__ = ["response_from_error"]

_logger = logging.getLogger(__name__)

ModelErrorFormer = TypeVar("ModelErrorFormer", bound=Callable[[Exception], LLMResponse])


def response_from_error(form_response_by: ModelErrorFormer) -> Callable[..., Callable]:
    def decorator(request_method: Callable[..., LLMResponse]) -> Callable[..., LLMResponse]:
        def wrapper(*args, **kwargs) -> LLMResponse:
            try:
                return request_method(*args, **kwargs)
            except Exception as error:
                _logger.error(f"`{error.__class__.__name__}` occurred: `{str(error)}`", exc_info=True)
                return form_response_by(error)

        return wrapper

    return decorator
