from unittest.mock import patch

import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from pydantic import BaseModel

from deps_gen_ai.common.insight_retrival.query import Query
from deps_gen_ai.common.insight_retrival.query.prompt_chain import Prompt, PromptChain
from deps_gen_ai.common.llm_response import LLMResponse
from tests.fakes import FakeLLM


class MockResponseModel(BaseModel):
    result: str


def test_from_raw_creates_query_correctly():
    prompts = ["prompt1", "prompt2"]
    query = Query.from_raw(prompts, MockResponseModel)

    assert len(query.chain.prompts) == 2
    assert query.chain.prompts[0].content == "prompt1"
    assert query.chain.prompts[1].content == "prompt2"
    assert query.response_model == MockResponseModel


def test_execute_single_prompt_no_structured_output():
    query = Query.from_raw(prompts=["Test prompt"])

    mock_llm = FakeLLM(responses=["Test response"])
    context_messages = [HumanMessage(content="Context")]

    result = query.execute(mock_llm, context_messages, "System instruction")

    assert result.content == "Test response"
    assert mock_llm.call_count == 1

    call_messages = mock_llm.invoke_calls[0]
    assert len(call_messages) == 3
    assert isinstance(call_messages[0], SystemMessage)
    assert call_messages[0].content == "System instruction"


def test_execute_multiple_prompts_chain():
    query = Query.from_raw(prompts=["First prompt", "Second prompt"])

    mock_llm = FakeLLM(responses=["First response", "Second response"])
    context_messages = [HumanMessage(content="Context")]

    result = query.execute(mock_llm, context_messages, "System instruction")

    assert result.content == "Second response"
    assert mock_llm.call_count == 2


def test_execute_with_structured_output():
    query = Query.from_raw(prompts=["Test prompt"], response_model=MockResponseModel)

    structured_response = {
        "raw": AIMessage(content="raw content"),
        "parsed": MockResponseModel(result="parsed result"),
        "parsing_error": None,
    }

    mock_llm = FakeLLM(responses=[structured_response])

    with patch("deps_gen_ai.common.llm_response.LLMResponse.from_structured_output") as mock_from_structured:
        mock_from_structured.return_value = LLMResponse(content="structured result")

        result = query.execute(mock_llm, [], "System instruction")

        mock_from_structured.assert_called_once_with(structured_response)


def test_execute_parsing_error_raises_runtime_error():
    query = Query.from_raw(prompts=["Test prompt"], response_model=MockResponseModel)

    error_response = {"raw": AIMessage(content="raw content"), "parsed": None, "parsing_error": "Failed to parse JSON"}

    mock_llm = FakeLLM(responses=[error_response])

    with pytest.raises(RuntimeError, match="Failed to parse structured response"):
        query.execute(mock_llm, [], "System instruction")


def test_execute_start_from_step_idx():
    query = Query.from_raw(prompts=["First prompt", "Second prompt", "Third prompt"])

    mock_llm = FakeLLM(responses=["Second response", "Third response"])

    result = query.execute(mock_llm, [], "System instruction", start_from_step_idx=1)

    assert result.content == "Third response"
    assert mock_llm.call_count == 2


def test_properties():
    prompts = [Prompt(content="First"), Prompt(content="Second")]
    query = Query(chain=PromptChain(prompts=prompts))

    assert query.first_prompt == prompts[0]
    assert query.chain_length == 2
