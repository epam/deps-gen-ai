from dataclasses import dataclass
from typing import Any

__all__ = ["Attachment"]


@dataclass
class Attachment:
    url: str
    name: str
    content_type: str

    def to_custom_content(self) -> dict[str, Any]:
        return {
            "custom_content": {
                "attachments": [
                    {
                        "type": self.content_type,
                        "url": self.url,
                    },
                ],
            },
        }
