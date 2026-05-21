from dataclasses import dataclass

__all__ = ["Prompt", "PromptChain"]


@dataclass
class Prompt:
    content: str


@dataclass
class PromptChain:
    prompts: list[Prompt]

    def __post_init__(self):
        if not self.prompts:
            raise ValueError("PromptChain must contain at least one prompt.")
