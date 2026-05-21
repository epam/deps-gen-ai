from typing import Protocol

from ...query_like import QueryLike

__all__ = ["IHaveQuery"]


class IHaveQuery(Protocol):
    def form_query(self) -> QueryLike:
        ...
