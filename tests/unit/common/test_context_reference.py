import pytest

from deps_gen_ai.common.context_reference import ContextReference, File, FileReference
from deps_gen_ai.common.page_span import PageSpan


def test_context_reference_with_entity_id():
    ref = ContextReference(entity_id="entity123")
    assert ref.entity_id == "entity123"
    assert ref.file is None


def test_context_reference_with_file():
    file_ref = FileReference(filepath="some/path/file.txt", blob=b"data")
    ref = ContextReference(file=file_ref)
    assert ref.file == file_ref
    assert ref.entity_id is None


def test_context_reference_invalid_both_entity_and_file():
    file_ref = FileReference(filepath="file.txt", blob=b"data")
    with pytest.raises(ValueError):
        ContextReference(entity_id="entity", file=file_ref)


def test_context_reference_invalid_none():
    with pytest.raises(ValueError):
        ContextReference()


def test_context_reference_from_raw_params_entity():
    ref = ContextReference.from_raw_params(entity_id="entity")
    assert ref.entity_id == "entity"
    assert ref.file is None


def test_context_reference_from_raw_params_file():
    ref = ContextReference.from_raw_params(filepath="a/b/c.pdf", blob=b"blob")
    assert ref.file is not None
    assert ref.file.filename == "c.pdf"


def test_context_reference_blob_filename_entity():
    ref = ContextReference(entity_id="ent")
    assert ref.blob_filename == "ent"


def test_context_reference_blob_filename_file():
    file_ref = FileReference(filepath="x/y/z.txt", blob=b"blob")
    ref = ContextReference(file=file_ref)
    assert ref.blob_filename == "z.txt"


def test_context_reference_blob_filename_with_pages():
    file_ref = FileReference(filepath="x/y/z.txt", blob=b"blob")
    pages = PageSpan(start=1, end=3)
    ref = ContextReference(file=file_ref, pages=pages)
    assert ref.blob_filename == "z.txt_1_3"


def test_context_reference_from_raw_params__files():
    expected_files = [
        File(filepath="asdfg/original/0.png"),
        File(filepath="asdfg/original/1.png"),
    ]
    ref = ContextReference.from_raw_params(
        entity_id="entity_id", files=["asdfg/original/0.png", "asdfg/original/1.png"]
    )

    assert ref.files == expected_files
    assert expected_files[0].filename == "asdfgoriginal0.png"
    assert expected_files[1].filename == "asdfgoriginal1.png"
