from typing import TypeAlias

from google.genai.types import File as GoogleNativeFile

__all__ = ["GoogleMultimodalContext"]

GoogleMultimodalContext: TypeAlias = list[str | GoogleNativeFile]
