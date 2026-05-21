import logging
from contextvars import ContextVar

import requests

from deps_gen_ai.exceptions import ContentLoadingFailed

from .auth import DepsTokenAuth

__all__ = ["GenericLoader"]


class GenericLoader:
    def __init__(
        self,
        base_url: str,
        timeout: int,
        user: ContextVar,
    ) -> None:
        self._base_url = base_url
        self._timeout = timeout
        self._user_context = user

        self._session = requests.Session()
        self._session.auth = DepsTokenAuth(self._user_context)

        self._logger = logging.getLogger(__name__)

    def _validate_response(self, response: requests.Response) -> None:
        if not response.ok:
            self._logger.error(
                "Failed to load content with status: `%s`, message: `%s`",
                response.status_code,
                response.content,
            )

            raise ContentLoadingFailed(
                f"Failed to load content with status: `{response.status_code}`, message: `{response.text}`",
            )
