import re
import uuid

import pytest

from deps_gen_ai.common import LLM, ContextType, ModelsMapper
from deps_gen_ai.exceptions import ModelNotFound

VendorCode = str

GEN_AI_MODELS = [
    "gpt-4o-mini-realtime-preview-2024-12-17",
    "gpt-4o-mini-2024-07-18",
    "gpt-4o-mini-2024-12-17",
    "gpt-4o-mini",
    "gpt-4o-mini-realtime-preview",
    "gpt-4o-2024-07-18",
    "gpt-4o-realtime-preview-2024-10-01",
    "gpt-4o-2024-11-20",
    "gpt-4o",
    "gpt-4o-audio-preview",
    "gpt-4-turbo-2024-04-09",
    "tts-1",
    "tts-1-1106",
    "dall-e-2",
    "whisper-1",
    "gpt-4o-mini-2024-07-18",
    "text-embedding-ada-002",
    "text-embedding-3-small-1",
    "text-embedding-3-large-1",
    "amazon.titan-tg1-large",
    "ai21.j2-grande-instruct",
    "ai21.j2-jumbo-instruct",
    "anthropic.claude",
    "anthropic.claude-instant-v1",
    "anthropic.claude-v3-opus",
    "anthropic.claude-v3-sonnet",
    "anthropic.claude-v3-5-sonnet",
    "anthropic.claude-v3-haiku",
    "stability.stable-diffusion-xl",
    "Llama-3-8B-Instruct",
    "llama-3-70b-instruct-awq",
]


def test_models__mapping_correct_mapping(llm_with_adjacent_vendor_code: tuple[LLM, VendorCode]) -> None:
    llm, vendor_code = llm_with_adjacent_vendor_code

    models_mapper = ModelsMapper([llm], [vendor_code])

    assert models_mapper.get_provider_model(llm.code) == vendor_code


def test_models__mapping__non_existing_code(llm_with_adjacent_vendor_code: tuple[LLM, VendorCode]) -> None:
    llm, vendor_code = llm_with_adjacent_vendor_code

    models_mapper = ModelsMapper([llm], [vendor_code])

    with pytest.raises(ModelNotFound):
        models_mapper.get_provider_model("non-existing-code")


@pytest.mark.parametrize(
    "model_regex, correctly_mapped_model",
    [
        (re.compile(r"(?i)^(?=.*gpt)(?=.*4o)(?=.*mini).*"), "gpt-4o-mini"),
        (re.compile(r"(?i)^(?=.*gpt)(?=.*4o)(?!.*mini).*"), "gpt-4o"),
        (re.compile(r"(?i)^(?=.*anthropic)(?=.*claude)(?=.*sonnet)(?=.*v3).*"), "anthropic.claude-v3-sonnet"),
        (re.compile(r"(?i)^(?=.*llama)(?=.*3)(?=.*70B)(?!.*llama2).*"), "llama-3-70b-instruct-awq"),
    ],
)
def test__handle_different_mappings(model_regex, correctly_mapped_model):
    model_code = uuid.uuid4().hex
    models_mapper = ModelsMapper(
        static_models=[
            LLM(code=model_code, name="t", context_type=ContextType.TEXT_BASED, vendor_code_regex=model_regex),
        ],
        provider_models=GEN_AI_MODELS,
    )

    assert models_mapper.get_provider_model(model_code) == correctly_mapped_model
