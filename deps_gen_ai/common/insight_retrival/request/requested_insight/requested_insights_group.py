from dataclasses import dataclass

from ...grouped_query import GroupedQuery
from ...query import Query
from ...types import ElementCode
from .i_have_prompt import IHaveQuery

__all__ = ["RequestedInsightsGroup"]


@dataclass
class RequestedInsightsGroup(IHaveQuery):
    elements: dict[ElementCode, Query]

    def form_query(self) -> GroupedQuery:
        return GroupedQuery(elements=self.elements)
