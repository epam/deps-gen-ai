import pytest
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import BaseModel

from deps_gen_ai.common.insight_retrival.grouped_query import GroupedQuery
from deps_gen_ai.common.insight_retrival.query import Query
from deps_gen_ai.common.llm_response import GroupedLLMResponse
from tests.fakes.langchain_llm import FakeLLM


class MockResponseModel(BaseModel):
    result: str


def test_execute_single_prompt_no_structured_output():
    grouped_query = GroupedQuery(
        elements={
            "element1": Query.from_raw(prompts=["First prompt"]),
            "element2": Query.from_raw(prompts=["Second prompt"]),
        }
    )

    parsed_response = {"element1": "First response", "element2": "Second response"}
    structured_response = {"raw": AIMessage("msg"), "parsed": parsed_response, "parsing_error": None}

    fake_llm = FakeLLM(responses=[structured_response])

    result = grouped_query.execute(fake_llm, [HumanMessage(content="Context")], "System instruction")

    assert isinstance(result, GroupedLLMResponse)
    assert len(result.elements) == 2
    assert result.elements["element1"].content == "First response"
    assert result.elements["element2"].content == "Second response"


def test_execute_multi_prompt_chain():
    grouped_query = GroupedQuery(elements={"element1": Query.from_raw(prompts=["First prompt", "Second prompt"])})

    # First response for grouped step - always dict
    parsed_response = {"element1": "First step response"}
    grouped_response = {"raw": AIMessage("msg"), "parsed": parsed_response, "parsing_error": None}

    # Second response for continuation
    continuation_response = "Final response"

    fake_llm = FakeLLM(responses=[grouped_response, continuation_response])

    result = grouped_query.execute(fake_llm, [], "System instruction")

    assert isinstance(result, GroupedLLMResponse)
    assert result.elements["element1"].content == "Final response"
    assert fake_llm.call_count == 2

    # Verify the continuation call had the right context
    continuation_call = fake_llm.invoke_calls[1]
    assert len(continuation_call) == 3  # System + Context message + Human message
    assert "First step response" in continuation_call[1].content


def test_mixed_query_types():
    grouped_query = GroupedQuery(
        elements={
            "simple": Query.from_raw(prompts=["Simple raw prompt"]),
            "structured": Query.from_raw(prompts=["Structured raw prompt"], response_model=MockResponseModel),
            "chain": Query.from_raw(prompts=["Chain first", "Chain second"]),
        }
    )

    # First grouped response - all values are raw (dict format)
    parsed_response = {
        "simple": "Simple response",
        "structured": {"result": "structured"},
        "chain": "Chain first response",
    }
    grouped_response = {"raw": AIMessage("msg"), "parsed": parsed_response, "parsing_error": None}

    chain_final = "Chain final response"

    fake_llm = FakeLLM(responses=[grouped_response, chain_final])

    result = grouped_query.execute(fake_llm, [], "System instruction")

    assert result.elements["simple"].content == "Simple response"
    assert result.elements["simple"].parsed is None

    assert result.elements["structured"].content == '{\n  "result": "structured"\n}'
    # Parsed remains as dict since LLMResponse.from_structured_output doesn't convert
    assert result.elements["structured"].parsed == {"result": "structured"}

    assert result.elements["chain"].content == "Chain final response"
    assert result.elements["chain"].parsed is None

    assert fake_llm.call_count == 2


def test_response_model_property_mixed_types():
    grouped_query = GroupedQuery(
        elements={
            "simple": Query.from_raw(prompts=["Simple"]),
            "structured": Query.from_raw(prompts=["Structured"], response_model=MockResponseModel),
            "multi_chain": Query.from_raw(prompts=["First", "Second"], response_model=MockResponseModel),
        }
    )

    response_model = grouped_query.response_model

    # Check that it's an OpenAPI v3 schema dict
    assert isinstance(response_model, dict)
    assert response_model["type"] == "object"
    assert response_model["title"] == "DynamicGroupedResponseModel"

    properties = response_model["properties"]
    assert "simple" in properties
    assert "structured" in properties
    assert "multi_chain" in properties

    # Simple field should be string type
    assert properties["simple"]["type"] == "string"

    # Structured field should have MockResponseModel schema
    assert properties["structured"]["$ref"] == "#/$defs/MockResponseModel"
    assert "MockResponseModel" in response_model["$defs"]

    # Multi-chain should be string regardless of response_model
    assert properties["multi_chain"]["type"] == "string"

    # All fields should be required
    assert set(response_model["required"]) == {"simple", "structured", "multi_chain"}


def test_execute_grouped_first_step_success():
    grouped_query = GroupedQuery(
        elements={
            "element1": Query.from_raw(prompts=["First prompt"]),
            "element2": Query.from_raw(prompts=["Second prompt"]),
        }
    )

    parsed_response = {"element1": "Response 1", "element2": "Response 2"}
    structured_response = {"raw": AIMessage("raw_msg"), "parsed": parsed_response, "parsing_error": None}

    fake_llm = FakeLLM(responses=[structured_response])

    result = grouped_query._execute_grouped_first_step(fake_llm, [], "System instruction")

    # Result should be dict of RawStructuredResponse objects
    assert isinstance(result, dict)
    assert "element1" in result
    assert "element2" in result

    assert result["element1"]["raw"].content == "Response 1"
    assert result["element2"]["raw"].content == "Response 2"
    assert result["element1"]["parsed"] is None
    assert result["element2"]["parsed"] is None
    assert result["element1"]["parsing_error"] is None
    assert result["element2"]["parsing_error"] is None

    assert fake_llm.call_count == 1


def test_execute_grouped_first_step_parsing_error():
    grouped_query = GroupedQuery(elements={"element1": Query.from_raw(prompts=["Test prompt"])})

    error_response = {"raw": AIMessage("raw"), "parsed": None, "parsing_error": "Failed to parse JSON"}

    fake_llm = FakeLLM(responses=[error_response])

    with pytest.raises(RuntimeError, match="Failed to parse structured response"):
        grouped_query._execute_grouped_first_step(fake_llm, [], "System instruction")


def test_create_dynamic_response_model():
    grouped_query = GroupedQuery(
        elements={
            "str_field": Query.from_raw(prompts=["Multi", "Chain"]),
            "model_field": Query.from_raw(prompts=["Single"], response_model=MockResponseModel),
        }
    )

    schema = grouped_query.response_model

    print(schema)
    # Verify schema structure
    assert schema["type"] == "object"
    assert schema["title"] == "DynamicGroupedResponseModel"

    properties = schema["properties"]
    assert "str_field" in properties
    assert "model_field" in properties

    # str_field should be string type (multi-chain)
    assert properties["str_field"]["type"] == "string"

    # model_field should have MockResponseModel schema (single chain with response_model)
    assert properties["model_field"]["$ref"] == "#/$defs/MockResponseModel"
    assert "MockResponseModel" in schema["$defs"]

    # Both fields should be required
    assert set(schema["required"]) == {"str_field", "model_field"}


def test_parse_grouped_response():
    grouped_query = GroupedQuery(
        elements={
            "string_elem": Query.from_raw(prompts=["Test"]),
            "dict_elem": Query.from_raw(prompts=["Test"], response_model=MockResponseModel),
        }
    )

    grouped_response = {
        "raw": AIMessage("raw_content", response_metadata={"test": "metadata"}),
        "parsed": {
            "string_elem": "Simple string response",
            "dict_elem": {"result": "structured response"},  # Always dict, not Pydantic
        },
        "parsing_error": None,
    }

    result = grouped_query._parse_grouped_response(grouped_response)

    assert isinstance(result, dict)
    assert len(result) == 2

    # String element
    string_result = result["string_elem"]
    assert string_result["parsed"] is None
    assert string_result["raw"].content == "Simple string response"
    assert string_result["parsing_error"] is None

    # Dict element (should be JSON serialized)
    dict_result = result["dict_elem"]
    assert dict_result["parsed"] == {"result": "structured response"}
    assert '"result": "structured response"' in dict_result["raw"].content
    assert dict_result["parsing_error"] is None

    # Both should preserve response metadata
    assert string_result["raw"].response_metadata == {"test": "metadata"}
    assert dict_result["raw"].response_metadata == {"test": "metadata"}


def test_execute_single_prompt_with_structured_output():
    grouped_query = GroupedQuery(
        elements={
            "element1": Query.from_raw(prompts=["First prompt"], response_model=MockResponseModel),
        }
    )

    # Parsed response is always a dict, even for structured output
    parsed_response = {"element1": {"result": "structured result"}}
    structured_response = {"raw": AIMessage("msg"), "parsed": parsed_response, "parsing_error": None}

    fake_llm = FakeLLM(responses=[structured_response])

    result = grouped_query.execute(fake_llm, [], "System instruction")

    assert isinstance(result, GroupedLLMResponse)
    # Content should be JSON string of the dict
    assert result.elements["element1"].content == '{\n  "result": "structured result"\n}'
    # Since LLMResponse.from_structured_output doesn't convert dict to Pydantic,
    # parsed will remain as dict
    assert result.elements["element1"].parsed == {"result": "structured result"}
    assert fake_llm.call_count == 1
