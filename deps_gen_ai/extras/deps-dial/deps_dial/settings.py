from pydantic import Field
from pydantic_settings import BaseSettings

__all__ = ["EPAMDialSettings"]


class EPAMDialSettings(BaseSettings):
    endpoint: str = Field(..., alias="EPAM_DIAL_ENDPOINT")
    api_key: str = Field(..., alias="EPAM_DIAL_API_KEY")
    api_version: str = Field(..., alias="EPAM_DIAL_API_VERSION")
