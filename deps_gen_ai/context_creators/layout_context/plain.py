import logging

from deps_gen_ai.common import ContextReference
from deps_gen_ai.exceptions import UnsupportedContextType

from ..interface import ICreateContext
from .loader import ILayoutLoader
from .model import DocumentLayout

__all__ = ["PlainLayoutContextCreator"]


class PlainLayoutContextCreator(ICreateContext[str]):
    def __init__(self, loader: ILayoutLoader) -> None:
        self._loader = loader
        self._logger = logging.getLogger(self.__class__.__name__)

    def context_of(self, context: ContextReference) -> str:
        if context.entity_id is None:
            raise UnsupportedContextType("To use layout context Entity reference must be passed!")

        raw_layout = self._loader.load_layout(context.entity_id)
        layout = DocumentLayout.from_raw(raw_layout)

        if context.pages is not None:
            layout.leave_only(context.pages)

        self._logger.info(f"Loaded layout for {context.entity_id=} with {len(layout.pages)} pages")

        return layout.textify()
