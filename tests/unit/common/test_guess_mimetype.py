import pytest

from deps_gen_ai.common.guess_mimetype import DEFAULT_CONTENT_TYPE, guess_content_type


@pytest.mark.parametrize(
    "filename,expected",
    [
        ("file.txt", "text/plain"),
        ("image.png", "image/png"),
        ("archive.zip", "application/zip"),
        ("document.pdf", "application/pdf"),
        ("file.unknownext", DEFAULT_CONTENT_TYPE),
        ("file", DEFAULT_CONTENT_TYPE),
        ("", DEFAULT_CONTENT_TYPE),
    ],
)
def test_guess_content_type(filename, expected):
    assert guess_content_type(filename) == expected
