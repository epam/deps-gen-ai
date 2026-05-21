import pytest

from deps_gen_ai.common import Blob


@pytest.mark.parametrize(
    "filename,expected_ext",
    [
        ("image.jpg", "jpeg"),  # override
        ("photo.JPG", "jpeg"),  # override, case-insensitive
        ("document.pdf", "pdf"),  # no override
        ("archive.tar.gz", "gz"),  # only last suffix
        ("noext", ""),  # no extension
    ],
)
def test_blob_file_extension(filename, expected_ext):
    blob = Blob(filename=filename, content=b"", content_type="")
    assert blob.file_extension == expected_ext
