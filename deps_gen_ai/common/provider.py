from dataclasses import dataclass

__all__ = ["Provider"]


@dataclass
class Provider:
    code: str
    name: str
