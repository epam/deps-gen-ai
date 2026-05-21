from pydantic import Field
from pydantic_settings import BaseSettings

__all__ = ["Settings"]


class Settings(BaseSettings):
    endpoint: str = Field(..., alias="AZURE_API_ENDPOINT")
    api_key: str = Field(..., alias="AZURE_API_KEY")
    api_version: str = Field(..., alias="AZURE_API_VERSION")
