from deps_gen_ai.common import PageSpan
from deps_gen_ai.context_creators.layout_context.model import DocumentLayout
from deps_gen_ai.context_creators.layout_context.raw_layout import RawDocumentLayout


def test_document_layout__from_raw(test_raw_layout: RawDocumentLayout) -> None:
    layout = DocumentLayout.from_raw(test_raw_layout)

    assert len(layout.pages) == 2

    assert layout.pages[0].page_number == 1
    assert len(layout.pages[0].paragraphs) == 2  # we don't see tableCell paragraph
    assert len(layout.pages[0].tables) == 1
    assert len(layout.pages[0].key_value_pairs) == 2
    assert len(layout.pages[0].images) == 2

    assert layout.pages[1].page_number == 2
    assert len(layout.pages[1].paragraphs) == 1
    assert len(layout.pages[1].tables) == 0
    assert len(layout.pages[1].key_value_pairs) == 0
    assert len(layout.pages[1].images) == 0

    assert "tableCell" not in [p.paragraph_id for p in layout.pages[0].paragraphs]


def test_document_layout__leave_only(test_raw_layout: RawDocumentLayout) -> None:
    layout = DocumentLayout.from_raw(test_raw_layout)

    assert len(layout.pages) == 2

    layout.leave_only(PageSpan(start=1, end=1))

    assert len(layout.pages) == 1
    assert layout.pages[0].page_number == 1


def test_end_to_end_textification(test_complex_layout: RawDocumentLayout, test_complex_layout__textified: str) -> None:
    layout = DocumentLayout.from_raw(test_complex_layout)

    textified = layout.textify().strip()

    assert textified == test_complex_layout__textified
