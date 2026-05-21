__all__ = ["BaseAIDialError", "ClientError"]


class BaseAIDialError(Exception):
    code = "ai_dial_exception"


class ClientError(BaseAIDialError):
    code = "proxy_exception"

    def __init__(self, internal_message: str, display_message: str = "") -> None:
        super().__init__(internal_message)

        self.display_message = display_message
