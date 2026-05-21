from typing import Protocol, TypeVar

from deps_gen_ai.common import ContextReference

TContext = TypeVar("TContext", covariant=True)

__all__ = ["ICreateContext"]


class ICreateContext(Protocol[TContext]):
    def context_of(self, context: ContextReference) -> TContext:
        ...
