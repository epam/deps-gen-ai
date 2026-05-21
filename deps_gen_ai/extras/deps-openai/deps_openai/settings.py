from pydantic import Field
from pydantic_settings import BaseSettings

__all__ = ["Settings"]


class Settings(BaseSettings):
    api_key: str = Field(..., alias="OPENAI_API_KEY")
