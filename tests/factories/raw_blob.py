import factory
from faker import Faker

__all__ = ["RawBlobFactory"]

_faker = Faker()


def _load_pdf(*args) -> bytes:
    with open("tests/data/article.pdf", "rb") as file:
        return file.read()


class RawBlobFactory(factory.Factory):
    class Meta:
        model = dict

    content: bytes = factory.LazyAttribute(_load_pdf)
    filename: str = _faker.file_name(extension="pdf")
    content_type: str = "application/pdf"
