from deps_gen_ai.common import USER_INSTRUCTION_PLACEHOLDER, SystemPromptBuilder


def test__form_system_prompt_without_custom_instructions():
    base_prompt = "Base prompt with placeholder: " + USER_INSTRUCTION_PLACEHOLDER

    builder = SystemPromptBuilder(base_prompt)
    expected_prompt = base_prompt.replace(USER_INSTRUCTION_PLACEHOLDER, "")

    assert builder.form_system_prompt() == expected_prompt


def test__form_system_prompt_with_custom_instructions():
    base_prompt = "Base prompt with placeholder: " + USER_INSTRUCTION_PLACEHOLDER
    custom_instructions = "Custom instructions"

    builder = SystemPromptBuilder(base_prompt).with_custom_instructions(custom_instructions)
    expected_prompt = base_prompt.replace(USER_INSTRUCTION_PLACEHOLDER, custom_instructions)

    assert builder.form_system_prompt() == expected_prompt
