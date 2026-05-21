from typing import TypedDict

__all__ = ["AttachmentMetadata"]


class AttachmentMetadata(TypedDict):
    name: str
    contentType: str
    url: str
    bucket: str

    resourceType: str
    nodeType: str
    contentLength: int
