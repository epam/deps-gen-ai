import logging
from http import HTTPStatus
from json import JSONDecodeError

import requests
from langchain_openai import AzureChatOpenAI
from openai import AzureOpenAI

from deps_gen_ai.common import Attachment, Blob, LLMParams, chat_init_kwargs

from ..exceptions import ClientError
from .auth import DialAuth
from .types import AttachmentMetadata, Bucket, DialDeployments

__all__ = ["EPAMDialClient"]

FIRST_ELEMENT = 0


class EPAMDialClient:
    DIAL_RAG_MODEL = "dial-rag"

    def __init__(self, api_version: str, endpoint: str, api_key: str) -> None:
        self._session = requests.Session()
        self._session.auth = DialAuth(api_key)

        self._endpoint = endpoint
        self._api_version = api_version
        self._api_key = api_key

        self._bucket_id: str | None = None

        self._logger = logging.getLogger(self.__class__.__name__)

    def get_models(self) -> list[str]:
        url = f"{self._endpoint}/openai/deployments"
        response = self._session.get(url, params=self._get_query_params())

        self._validate_response(response)

        deployments: DialDeployments = response.json()
        return [deployment["model"] for deployment in deployments["data"]] + [self.DIAL_RAG_MODEL]

    def as_langchain_client(self, model: str, params: LLMParams) -> AzureChatOpenAI:
        return AzureChatOpenAI(
            model=model,
            azure_endpoint=self._endpoint,
            openai_api_key=self._api_key,
            openai_api_version=self._api_version,
            **chat_init_kwargs(params),
        )

    def as_openai_client(self) -> AzureOpenAI:
        return AzureOpenAI(
            azure_endpoint=self._endpoint,
            api_key=self._api_key,
            api_version=self._api_version,
        )

    @property
    def bucket_id(self) -> str:
        if self._bucket_id is None:
            self._bucket_id = self._fetch_bucket_id()

        return self._bucket_id

    def attachment_of(self, filename: str) -> Attachment | None:
        url = f"{self._endpoint}/v1/metadata/files/{self.bucket_id}/{filename}"
        response = self._session.get(url, params=self._get_query_params())

        if response.status_code == HTTPStatus.NOT_FOUND:
            return None

        self._validate_response(response)

        metadata: AttachmentMetadata = response.json()
        return Attachment(
            content_type=metadata["contentType"],
            url=metadata["url"],
            name=filename,
        )

    def upload_file(self, filename: str, blob: Blob) -> Attachment:
        url = f"{self._endpoint}/v1/files/{self.bucket_id}/{filename}"
        files = {"file": (filename, blob.content, blob.content_type)}

        response = self._session.put(url, files=files, params=self._get_query_params())

        self._validate_response(response)

        metadata: AttachmentMetadata = response.json()
        return Attachment(
            content_type=metadata["contentType"],
            url=metadata["url"],
            name=metadata["name"],
        )

    def _fetch_bucket_id(self) -> str:
        url = f"{self._endpoint}/v1/bucket"
        response = self._session.get(url, params=self._get_query_params())

        self._validate_response(response)

        bucket_info: Bucket = response.json()
        return bucket_info["bucket"]

    def _validate_response(self, response: requests.Response) -> None:
        if not response.ok:
            raise ClientError(
                internal_message=f"Request failed with code <{response.status_code}>: '{response.text}'",
                display_message=self._display_message_from_error_response(response),
            )

    def _display_message_from_error_response(self, response: requests.Response) -> str:
        default_display_message = "Failed to communicate with Dial"

        try:
            error_data = response.json()
        except JSONDecodeError:
            return default_display_message

        return error_data.get("error", {}).get("display_message", default_display_message)

    def _get_query_params(self, **extra_params: str) -> dict[str, str]:
        return {
            "api-version": self._api_version,
            **extra_params,
        }
