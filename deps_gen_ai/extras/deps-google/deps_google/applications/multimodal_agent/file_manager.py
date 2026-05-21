import http
import io
import logging
import re
from pathlib import Path
from typing import Optional

from google import genai
from google.genai.errors import ClientError
from google.genai.types import File as GoogleNativeFile
from google.genai.types import UploadFileConfig

from deps_gen_ai.common import Blob, ContextReference
from deps_gen_ai.context_creators import (
    PlainBlobContextCreator,
    PlainLayoutContextCreator,
)

from ..multimodal_context import GoogleMultimodalContext

__all__ = ["GoogleFileManager"]


class GoogleFileManager:
    _MAX_GOOGLE_FILENAME_LEN = 40

    def __init__(
        self, api_key: str, environment: str, blob_cc: PlainBlobContextCreator, layout_cc: PlainLayoutContextCreator
    ) -> None:
        self._api = genai.Client(api_key=api_key)
        self._blob_context_creator = blob_cc
        self._layout_context_creator = layout_cc
        self._environment = environment.lower()

        self._logger = logging.getLogger(self.__class__.__name__)

    def context_of(self, context: ContextReference) -> GoogleMultimodalContext:
        google_files = []

        document_layout = self._layout_context_creator.context_of(context)
        google_files.append(document_layout)

        if context.files is not None:
            for file in context.files:
                google_filename: str = self._google_filename_from(file.filename)

                if (google_file := self._get_file_from_google(google_filename)) is None:
                    blob = self._blob_context_creator.blob_from_path(file.filepath)
                    google_file = self._upload_file_to_google(google_filename, blob)

                google_files.append(google_file)

        return google_files

    def _get_file_from_google(self, file_id: str) -> Optional[GoogleNativeFile]:
        try:
            return self._api.files.get(name=file_id)
        except ClientError as exc:
            if exc.code in {http.HTTPStatus.NOT_FOUND, http.HTTPStatus.FORBIDDEN}:
                return None
            raise

    def _upload_file_to_google(self, filename: str, blob: Blob) -> GoogleNativeFile:
        self._logger.info(
            f"Uploading file `{blob.filename}` of type `{blob.content_type}` into Google to `{filename}`.",
        )

        with io.BytesIO(blob.content) as file_stream:
            return self._api.files.upload(
                file=file_stream,
                config=UploadFileConfig(
                    name=filename,
                    mime_type=blob.content_type,
                ),
            )

    def _google_filename_from(self, base_filename: str) -> str:
        filename_stem = Path(base_filename).stem
        filename = re.sub(r"[^a-z0-9]", "", f"{self._environment}{filename_stem}".lower())

        return filename[-self._MAX_GOOGLE_FILENAME_LEN :]
