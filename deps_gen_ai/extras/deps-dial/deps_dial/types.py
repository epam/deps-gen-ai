from typing import Any

from deps_gen_ai.common import RawChatMessage

__all__ = ["RawDialRagMessage"]


class RawDialRagMessage(RawChatMessage):
    custom_content: dict[str, Any]
