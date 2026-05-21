from requests import PreparedRequest
from requests.auth import AuthBase

__all__ = ["DialAuth"]


class DialAuth(AuthBase):
    _DIAL_API_KEY_HEADER = "Api-Key"

    def __init__(self, api_key: str) -> None:
        self._api_key = api_key

    def __call__(self, request: PreparedRequest) -> PreparedRequest:
        request.headers[self._DIAL_API_KEY_HEADER] = self._api_key

        return request
