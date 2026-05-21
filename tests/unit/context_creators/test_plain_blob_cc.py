from copy import deepcopy
from typing import Callable

from deps_gen_ai.common import ContextReference, PageSpan, RawBlob
from deps_gen_ai.context_creators.blob_context import PlainBlobContextCreator
from deps_gen_ai.context_creators.blob_context.page_extraction import BlobPageExtractor
from tests.fakes import FakeBlobLoader, FakeFileLoader


def test_plain_blob_cc__context_of(
    fake_blob_loader: FakeBlobLoader,
    plain_blob_cc: PlainBlobContextCreator,
    raw_blob_factory: Callable[..., RawBlob],
) -> None:
    raw_blob = raw_blob_factory()
    fake_blob_loader.set_blob(raw_blob)

    blob_obj = plain_blob_cc.context_of(ContextReference.from_raw_params(entity_id="fake-id"))

    assert blob_obj.content == raw_blob["content"]
    assert blob_obj.content_type == raw_blob["content_type"]
    assert blob_obj.filename == raw_blob["filename"]


def test_plain_blob_cc__context_of__with_pages(
    fake_blob_loader: FakeBlobLoader,
    plain_blob_cc: PlainBlobContextCreator,
    raw_blob_factory: Callable[..., RawBlob],
) -> None:
    raw_blob = raw_blob_factory()
    copied_blob = deepcopy(raw_blob)

    fake_blob_loader.set_blob(raw_blob)

    span = PageSpan(start=1, end=1)
    blob_obj = plain_blob_cc.context_of(
        ContextReference.from_raw_params(entity_id="fake-id", pages=span),
    )

    assert blob_obj.content == BlobPageExtractor.from_loader_response(copied_blob).extract(span)
    assert blob_obj.content_type == raw_blob["content_type"]
    assert blob_obj.filename == raw_blob["filename"]


def test_plain_blob_cc__blob_from_path(
    fake_file_loader: FakeFileLoader,
    plain_blob_cc: PlainBlobContextCreator,
    raw_blob_factory: Callable[..., RawBlob],
):
    raw_blob = raw_blob_factory()

    fake_file_loader.set_file(raw_blob)

    blob_obj = plain_blob_cc.blob_from_path("file_path")

    assert blob_obj.content == raw_blob["content"]
    assert blob_obj.content_type == raw_blob["content_type"]
    assert blob_obj.filename == raw_blob["filename"]
