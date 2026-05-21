import re
from dataclasses import dataclass, field

from .context_type import ContextType

__all__ = ["LLM"]


@dataclass
class LLM:
    name: str
    code: str
    context_type: ContextType
    vendor_code_regex: re.Pattern
    description: str = ""
    legacy: bool = False
    parameter_support: list[str] = field(default_factory=list)
