from dataclasses import dataclass
from pathlib import Path

__all__ = ["Blob"]

_overrides = {
    "jpg": "jpeg",
}


@dataclass
class Blob:
    filename: str
    content: bytes
    content_type: str

    @property
    def file_extension(self) -> str:
        if (extension := Path(self.filename).suffix.lstrip(".").lower()) in _overrides:
            return _overrides[extension]

        return extension
