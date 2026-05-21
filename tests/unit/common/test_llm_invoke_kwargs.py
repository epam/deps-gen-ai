from deps_gen_ai.common import LLMParams
from deps_gen_ai.common.llm_invoke_kwargs import chat_init_kwargs


def test_chat_init_kwargs__no_params__empty_dict():
    params = LLMParams()
    result = chat_init_kwargs(params)

    assert result == {}


def test_chat_init_kwargs__with_model_kwargs__merged():
    params = LLMParams(temperature=0.5, top_p=0.9, model_kwargs={"reasoning_effort": "high"})
    result = chat_init_kwargs(params)

    assert result == {"temperature": 0.5, "top_p": 0.9, "reasoning_effort": "high"}
