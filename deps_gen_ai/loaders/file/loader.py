from cgi import parse_header
from urllib.parse import unquote

import requests

from deps_gen_ai.common import DEFAULT_CONTENT_TYPE, RawBlob, guess_content_type
from deps_gen_ai.context_creators.blob_context.file_loader import IFileLoader
from deps_gen_ai.exceptions import ContentLoadingFailed

from ..generic import GenericLoader

__all__ = ["FileLoader"]


class FileLoader(IFileLoader, GenericLoader):
    CONTENT_DISPOSITION_HEADER = "Content-Disposition"
    CONTENT_TYPE_HEADER = "Content-Type"

    def load_file(self, filepath: str) -> RawBlob:
        response = self._session.get(
            f"{self._base_url}/api/storage/v1/file/{filepath}",
            timeout=self._timeout,
        )

        self._validate_response(response)

        return self._raw_blob_from_response(filepath=filepath, response=response)

    def _raw_blob_from_response(
        self,
        filepath: str,
        response: requests.Response,
    ) -> RawBlob:
        try:
            _, params = parse_header(response.headers[self.CONTENT_DISPOSITION_HEADER])
            content_type = response.headers[self.CONTENT_TYPE_HEADER]
            filename = unquote(params["filename"])

            return RawBlob(
                filename=filename,
                content_type=guess_content_type(filename) if content_type == DEFAULT_CONTENT_TYPE else content_type,
                content=response.content,
            )
        except KeyError as error:
            self._logger.error(
                f"Failed to extract {error} from response of {filepath} headers: `{response.headers}`",
            )

            raise ContentLoadingFailed(f"Failed to extract content from response for image '{filepath}'")
