import json

from deps_gen_ai.context_creators.layout_context import ILayoutLoader
from deps_gen_ai.context_creators.layout_context.raw_layout import RawDocumentLayout

__all__ = ["FakeLayoutLoader"]


class FakeLayoutLoader(ILayoutLoader):
    def load_layout(self, entity_id: str) -> RawDocumentLayout:
        with open("tests/data/raw-layout.json") as json_file:
            return json.load(json_file)
