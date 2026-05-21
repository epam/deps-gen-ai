from typing import Any, TypeAlias, TypedDict, TypeVar

from langchain_core.messages import AIMessage
from pydantic import BaseModel

__all__ = ["RawStructuredResponse", "OpenAPIV3Schema", "TResponseModel"]

OpenAPIV3Schema: TypeAlias = dict[str, Any]
TResponseModel = TypeVar("TResponseModel", bound=BaseModel | OpenAPIV3Schema)


class RawStructuredResponse(TypedDict):
    raw: AIMessage
    parsed: BaseModel | dict[str, Any] | None
    parsing_error: Exception | None
