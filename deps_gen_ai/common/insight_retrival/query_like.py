from typing import TypeAlias

from .grouped_query import GroupedQuery
from .query import Query

__all__ = ["QueryLike"]

QueryLike: TypeAlias = Query | GroupedQuery
