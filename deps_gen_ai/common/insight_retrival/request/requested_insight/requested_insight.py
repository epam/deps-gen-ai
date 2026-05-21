from dataclasses import dataclass

from ...query import Query
from ...types import ElementCode
from .i_have_prompt import IHaveQuery

__all__ = ["RequestedInsight"]


@dataclass
class RequestedInsight(IHaveQuery):
    code: ElementCode
    query: Query

    def form_query(self) -> Query:
        return self.query
