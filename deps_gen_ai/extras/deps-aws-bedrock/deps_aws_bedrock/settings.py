from pydantic import Field
from pydantic_settings import BaseSettings

__all__ = ["Settings"]


class Settings(BaseSettings):
    access_key: str = Field(..., alias="AWS_BEDROCK_ACCESS_KEY_ID")
    secret_key: str = Field(..., alias="AWS_BEDROCK_SECRET_ACCESS_KEY")
    region: str = Field(..., alias="AWS_BEDROCK_REGION")
    max_tokens: int = Field(default=3000, alias="AWS_BEDROCK_MAX_TOKENS")  # noqa: WPS432
