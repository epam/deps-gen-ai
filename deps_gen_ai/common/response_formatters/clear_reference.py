from typing import Callable

from ..llm_response import AnyLLMResponse, GroupedLLMResponse, LLMResponse

__all__ = ["clear_references"]


def clear_references(decorated: Callable[..., AnyLLMResponse]) -> Callable[..., AnyLLMResponse]:
    def wrapper(*args, **kwargs) -> AnyLLMResponse:
        response = decorated(*args, **kwargs)

        if isinstance(response, GroupedLLMResponse):
            for llm_response in response.elements.values():
                llm_response.clear_references()
        elif isinstance(response, LLMResponse):
            response.clear_references()
        else:
            raise RuntimeError(
                f"Unexpected response type: {type(response)}. Expected LLMResponse or GroupedLLMResponse.",
            )

        return response

    return wrapper
