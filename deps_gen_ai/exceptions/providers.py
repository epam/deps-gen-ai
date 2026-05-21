from .base import NotFoundError

__all__ = ["ProviderNotFound", "ModelNotFound"]


class ProviderNotFound(NotFoundError):
    def __init__(self, name: str) -> None:
        super().__init__(f"Provider with name `{name}` not found.")


class ModelNotFound(NotFoundError):
    def __init__(self, model: str) -> None:
        super().__init__(f"Model `{model}` not found.")
