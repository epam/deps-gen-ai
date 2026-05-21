import pytest

from deps_gen_ai.common import LLMParams


def test_llm_params__backward_compatibility__ok():
    params = LLMParams(temperature=0.5, top_p=0.9)

    assert params.temperature == 0.5
    assert params.top_p == 0.9
    assert params.model_kwargs is None


def test_llm_params__with_model_kwargs__ok():
    params = LLMParams(
        temperature=0.7,
        top_p=0.95,
        model_kwargs={"reasoning_effort": "high", "max_tokens": 1000},
    )

    assert params.temperature == 0.7
    assert params.top_p == 0.95
    assert params.model_kwargs == {"reasoning_effort": "high", "max_tokens": 1000}


def test_llm_params__defaults_to_none__ok():
    params = LLMParams()

    assert params.temperature is None
    assert params.top_p is None
    assert params.model_kwargs is None
