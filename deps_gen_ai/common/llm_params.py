from dataclasses import dataclass
from typing import Any

__all__ = ["LLMParams"]


@dataclass
class LLMParams:
    temperature: float | None = None
    top_p: float | None = None
    model_kwargs: dict[str, Any] | None = None
