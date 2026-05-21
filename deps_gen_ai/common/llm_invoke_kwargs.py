from typing import Any

from deps_gen_ai.common.llm_params import LLMParams

__all__ = [
    "chat_init_kwargs",
]


def chat_init_kwargs(params: LLMParams) -> dict[str, Any]:
    result: dict[str, Any] = {}
    if params.temperature is not None:
        result["temperature"] = params.temperature
    if params.top_p is not None:
        result["top_p"] = params.top_p
    if params.model_kwargs:
        result.update(params.model_kwargs)
    return result
