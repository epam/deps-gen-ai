import re

from typing_extensions import TypedDict

from deps_gen_ai.common import ContextType

__all__ = ["ProvidersConfig", "LLMConfig"]


class LLMConfigBase(TypedDict, total=True):
    name: str
    code: str
    context_type: ContextType
    vendor_code_regex: re.Pattern
    description: str


class LLMConfig(LLMConfigBase, total=False):
    legacy: bool
    parameter_support: list[str]


class ProvidersConfig(TypedDict):
    providers: dict[str, dict[str, list[LLMConfig]]]
