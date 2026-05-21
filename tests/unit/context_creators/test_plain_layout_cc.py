from deps_gen_ai.common import ContextReference, PageSpan
from deps_gen_ai.context_creators import ILayoutLoader, PlainLayoutContextCreator
from deps_gen_ai.context_creators.layout_context.model import DocumentLayout


def test_plain_layout_cc__context_of(
    fake_layout_loader: ILayoutLoader,
    plain_layout_cc: PlainLayoutContextCreator,
    test_raw_layout,
) -> None:
    textified_layout = plain_layout_cc.context_of(ContextReference.from_raw_params(entity_id="fake-id"))

    target_layout = DocumentLayout.from_raw(test_raw_layout)

    assert textified_layout == target_layout.textify()


def test_plain_layout_cc__context_of__with_pages(
    fake_layout_loader: ILayoutLoader,
    plain_layout_cc: PlainLayoutContextCreator,
    test_raw_layout,
) -> None:
    textified_layout = plain_layout_cc.context_of(
        ContextReference.from_raw_params(entity_id="fake-id", pages=PageSpan(start=1, end=1)),
    )

    target_layout = DocumentLayout.from_raw(
        {"pages": [test_raw_layout["pages"][0]]},
    )

    assert textified_layout == target_layout.textify()
