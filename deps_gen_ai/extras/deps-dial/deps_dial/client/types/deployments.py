from typing import TypedDict

__all__ = ["DialDeployments"]


class ScaleSettings(TypedDict):
    scale_type: str


class Features(TypedDict):
    rate: bool
    tokenize: bool
    truncate_prompt: bool
    configuration: bool
    system_prompt: bool
    tools: bool
    seed: bool
    url_attachments: bool
    folder_attachments: bool


class Deployment(TypedDict):
    id: str
    model: str
    owner: str
    object: str
    status: str
    created_at: int
    updated_at: int
    scale_settings: ScaleSettings
    features: Features


class DialDeployments(TypedDict):
    data: list[Deployment]
