from pydantic import Field
from pydantic_settings import BaseSettings

from deps_gen_ai.common.llms_config import ProvidersConfig
from deps_gen_ai.providers import ProviderCode

__all__ = ["Settings"]


class ExtractionSettings(BaseSettings):
    default_max_fields_per_request: int = Field(
        default=10,
        alias="DEFAULT_MAX_FIELDS_PER_REQUEST",
        description="The number of fields to be extracted in a single LLM request during LLM Extraction. "
        "The higher the number the more cost effective the request is, but less accurate the results are.",
    )


class DocumentServiceSettings(BaseSettings):
    url: str = Field(..., alias="DOCUMENT_SERVICE_URL")
    timeout: int = Field(default=120, alias="DOCUMENT_SERVICE_TIMEOUT")


class FileServiceSettings(BaseSettings):
    url: str = Field(..., alias="FILE_SERVICE_URL")
    timeout: int = Field(default=120, alias="FILE_SERVICE_TIMEOUT")


class ParsingServiceSettings(BaseSettings):
    url: str = Field(..., alias="PARSING_SERVICE_URL")
    timeout: int = Field(default=120, alias="PARSING_SERVICE_TIMEOUT")


class FileStorageSettings(BaseSettings):
    url: str = Field(..., alias="FILE_STORAGE_URL")
    timeout: int = Field(default=120, alias="FILE_STORAGE_TIMEOUT")


class Settings(BaseSettings):
    supported_providers: list[ProviderCode] = Field(..., alias="SUPPORTED_PROVIDERS")
    llms_config: ProvidersConfig = Field(..., alias="LLMS_CONFIG")
    extraction: ExtractionSettings = ExtractionSettings()

    document_service: DocumentServiceSettings = DocumentServiceSettings()
    file_service: FileServiceSettings = FileServiceSettings()
    parsing_service: ParsingServiceSettings = ParsingServiceSettings()
    file_storage: FileStorageSettings = FileStorageSettings()
