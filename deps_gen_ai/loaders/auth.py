import json

import requests

__all__ = ["DepsTokenAuth"]


class DepsTokenAuth(requests.auth.AuthBase):
    DEPS_TOKEN_HEADER = "deps-token"

    def __init__(self, user_context) -> None:
        self._user_context = user_context

    def __call__(self, request: requests.PreparedRequest) -> requests.PreparedRequest:
        request.headers.update(self._make_deps_token_header())

        return request

    def _make_deps_token_header(self):
        return {self.DEPS_TOKEN_HEADER: json.dumps(self._user_context.get(None))}
