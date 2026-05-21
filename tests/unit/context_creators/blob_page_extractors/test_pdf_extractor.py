from typing import Callable

import pypdfium2
import pytest

from deps_gen_ai.common import PageSpan, RawBlob
from deps_gen_ai.context_creators.blob_context.page_extraction import BlobPageExtractor
from deps_gen_ai.exceptions.context_creation import PageExtractionUnsupported


def _compare_pdf_bytes(
    extracted_pdf_bytes: bytes,
    expected_pdf_bytes: bytes,
) -> None:
    extracted_pdf = pypdfium2.PdfDocument(extracted_pdf_bytes)
    expected_pdf = pypdfium2.PdfDocument(expected_pdf_bytes)

    assert len(extracted_pdf) == len(expected_pdf)

    for extracted_page, expected_page in zip(extracted_pdf, expected_pdf):
        assert extracted_page.get_textpage().count_chars() == expected_page.get_textpage().count_chars()

    extracted_pdf.close()
    expected_pdf.close()


def test_page_extraction__only_needed_pages_left(
    raw_blob_factory: Callable[..., RawBlob],
    blob__first_page_only__bytes: bytes,
) -> None:
    raw_blob = raw_blob_factory()
    span = PageSpan(start=1, end=1)

    extracted_pdf_bytes = BlobPageExtractor.from_loader_response(raw_blob).extract(span)

    _compare_pdf_bytes(extracted_pdf_bytes, blob__first_page_only__bytes)


def test_page_extraction__only_needed_pages_left__multiple_pages(
    raw_blob_factory: Callable[..., RawBlob],
    blob__three_page_only__bytes: bytes,
) -> None:
    raw_blob = raw_blob_factory()
    span = PageSpan(start=1, end=3)

    extracted_pdf_bytes = BlobPageExtractor.from_loader_response(raw_blob).extract(span)

    _compare_pdf_bytes(extracted_pdf_bytes, blob__three_page_only__bytes)


def test_page_extraction__max_pages_truncation(
    raw_blob_factory: Callable[..., RawBlob],
    blob__bytes: bytes,
) -> None:
    raw_blob = raw_blob_factory()
    span = PageSpan(start=1, end=100)

    extracted_pdf_bytes = BlobPageExtractor.from_loader_response(raw_blob).extract(span)

    _compare_pdf_bytes(extracted_pdf_bytes, blob__bytes)


def test_page_extraction__unsupported_format() -> None:
    with pytest.raises(PageExtractionUnsupported):
        BlobPageExtractor(b"", "unsupported_format").extract(PageSpan(start=1, end=1))
