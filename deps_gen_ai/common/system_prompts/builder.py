from .constants import USER_INSTRUCTION_PLACEHOLDER

__all__ = ["SystemPromptBuilder"]


class SystemPromptBuilder:
    def __init__(self, base_prompt: str) -> None:
        self._base_prompt = base_prompt
        self._custom_instructions: str | None = None

    @classmethod
    def using_base_prompt(cls, prompt: str) -> "SystemPromptBuilder":
        return cls(prompt)

    def with_custom_instructions(self, custom_instructions: str) -> "SystemPromptBuilder":
        self._custom_instructions = custom_instructions
        return self

    def form_system_prompt(self) -> str:
        if self._custom_instructions is None:
            return self._base_prompt.replace(USER_INSTRUCTION_PLACEHOLDER, "")

        return self._base_prompt.replace(USER_INSTRUCTION_PLACEHOLDER, self._custom_instructions)
