import pytest

from deps_gen_ai.common import PageSpan
from deps_gen_ai.exceptions import InvalidPageSpan


def test_page_span__valid_numbers() -> None:
    page_span = PageSpan(start=1, end=2)
    assert page_span.start == 1
    assert page_span.end == 2


def test_page_span__start_less_than_1__error() -> None:
    with pytest.raises(InvalidPageSpan):
        PageSpan(start=0, end=2)


def test_page_span__start_greater_than_end__error() -> None:
    with pytest.raises(InvalidPageSpan):
        PageSpan(start=2, end=1)


def test_page_span__contains() -> None:
    page_span = PageSpan(start=1, end=3)

    assert 1 in page_span
    assert 2 in page_span
    assert 3 in page_span
    assert 0 not in page_span
    assert 4 not in page_span
