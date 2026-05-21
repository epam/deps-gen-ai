from typing import TypedDict

__all__ = ["RawBlob"]


class RawBlob(TypedDict):
    content: bytes
    filename: str
    content_type: str
