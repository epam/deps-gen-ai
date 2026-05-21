from dataclasses import dataclass

from ..raw_layout import RawKeyValue

__all__ = ["KeyValue"]


@dataclass
class KeyValue:
    key: str
    value: str | None

    @classmethod
    def from_raw(cls, pair: RawKeyValue) -> "KeyValue":
        value = pair["value"]["content"] if pair["value"] else None

        return cls(key=pair["key"]["content"], value=value)

    def textify(self) -> str:
        value = self.value.strip() if self.value else "None"
        return f"`{self.key.strip()}`: `{value}`"
