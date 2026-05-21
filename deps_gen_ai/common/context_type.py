from enum import Enum

__all__ = ["ContextType"]


class ContextType(str, Enum):
    TEXT_BASED = "text-based"
    BLOB_BASED = "blob-based"
    MULTIMODAL = "multimodal"
