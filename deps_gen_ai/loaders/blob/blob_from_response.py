import logging
from cgi import parse_header
from urllib.parse import unquote

import requests

from deps_gen_ai.common import DEFAULT_CONTENT_TYPE, RawBlob, guess_content_type
from deps_gen_ai.exceptions import ContentLoadingFailed

CONTENT_DISPOSITION_HEADER = "Content-Disposition"
CONTENT_TYPE_HEADER = "Content-Type"

_logger = logging.getLogger(__name__)


def raw_blob_from_response(entity_id: str, response: requests.Response) -> RawBlob:
    try:
        _, params = parse_header(response.headers[CONTENT_DISPOSITION_HEADER])
        content_type = response.headers[CONTENT_TYPE_HEADER]
        filename = unquote(params["filename"])

        return RawBlob(
            filename=filename,
            content_type=guess_content_type(filename) if content_type == DEFAULT_CONTENT_TYPE else content_type,
            content=response.content,
        )
    except KeyError as error:
        _logger.error(
            f"Failed to extract {error} from response of {entity_id} headers: `{response.headers}`",
        )

        raise ContentLoadingFailed(f"Failed to extract content from response for entity '{entity_id}'")
