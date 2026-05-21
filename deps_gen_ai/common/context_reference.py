import os
from dataclasses import dataclass

from .guess_mimetype import guess_content_type
from .page_span import PageSpan
from .types import RawBlob

__all__ = ["ContextReference"]


@dataclass
class FileReference:
    filepath: str
    blob: bytes

    def __post_init__(self) -> None:
        if not (bool(self.filepath) and bool(self.blob)):
            raise ValueError("Context reference is invalid! To reference file we need both filepath and file content!")

    def to_raw(self) -> RawBlob:
        return {
            "filename": self.filename,
            "content": self.blob,
            "content_type": guess_content_type(self.filename),
        }

    @property
    def filename(self) -> str:
        return os.path.basename(self.filepath)


@dataclass
class File:
    filepath: str

    @property
    def filename(self) -> str:
        return self.filepath.replace("/", "")


@dataclass
class ContextReference:
    entity_id: str | None = None
    file: FileReference | None = None
    pages: PageSpan | None = None
    files: list[File] | None = None

    def __post_init__(self) -> None:
        if not any([bool(self.entity_id), bool(self.file)]):
            raise ValueError("No context reference was passed!")
        if self.entity_id is not None and (self.file is not None):
            raise ValueError("Context reference is invalid! We can't reference both file and DEPS entity!")

    @classmethod
    def from_raw_params(
        cls,
        entity_id: str | None = None,
        filepath: str | None = None,
        blob: bytes | None = None,
        pages: PageSpan | None = None,
        files: list[str] | None = None,
    ) -> "ContextReference":
        file_ref = None
        if filepath is not None or blob is not None:
            file_ref = FileReference(filepath=filepath, blob=blob)
        if files is not None:
            files = [File(filepath=path) for path in files]  # type: ignore

        return ContextReference(entity_id=entity_id, file=file_ref, pages=pages, files=files)  # type: ignore

    @property
    def blob_filename(self) -> str:
        filename_base = self.entity_id if self.entity_id is not None else self.file.filename

        if self.pages is not None:
            return f"{filename_base}_{self.pages.start}_{self.pages.end}"

        return filename_base
