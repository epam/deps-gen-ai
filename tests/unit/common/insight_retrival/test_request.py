import pytest

from deps_gen_ai.common import (
    GROUPED_INSIGHTS_RETRIVAL_PROMPT,
    InsightsRetrivalConfig,
    InsightsRetrivalRequest,
    RequestedInsight,
    RequestedInsightsGroup,
    SystemPromptBuilder,
)
from deps_gen_ai.constants import DEFAULT_TEMPERATURE


def test_insights_retrival_config_valid():
    config = InsightsRetrivalConfig(retrival_group_size=2, temperature=0.5, top_p=0.5)
    assert config.retrival_group_size == 2
    assert config.temperature == 0.5
    assert config.top_p == 0.5


def test_insights_retrival_config_invalid_group_size():
    with pytest.raises(ValueError, match="retrival_group_size must be greater than 0!"):
        InsightsRetrivalConfig(retrival_group_size=0)


def test_insights_retrival_config_invalid_temperature():
    with pytest.raises(ValueError, match="Temperature value must be between 0 and 2!"):
        InsightsRetrivalConfig(retrival_group_size=2, temperature=2.5)


def test_insights_retrival_config_invalid_top_p():
    with pytest.raises(ValueError, match="TopP value must be between 0 and 1!"):
        InsightsRetrivalConfig(retrival_group_size=2, top_p=1.5)


def test_insights_retrival_request_initialization():
    elements = {"element1": "prompt1", "element2": "prompt2"}
    request = InsightsRetrivalRequest.from_raw_params(
        provider="provider",
        model="model",
        entity_id="entity_id",
        elements=elements,
        retrival_group_size=2,
        raw_llm_params={},
    )

    assert request.provider == "provider"
    assert request.model == "model"
    assert request.context.entity_id == "entity_id"
    assert request.elements == elements
    assert request.config.retrival_group_size == 2
    assert request.config.temperature == 0.0
    assert request.config.top_p is None
    assert request.config.model_kwargs is None


def test_insights_retrival_request_use_grouping():
    elements = {"element1": "prompt1", "element2": "prompt2"}
    request = InsightsRetrivalRequest.from_raw_params(
        provider="provider",
        model="model",
        entity_id="entity_id",
        elements=elements,
        retrival_group_size=2,
        raw_llm_params={},
    )

    assert request.use_grouping() is True


def test_insights_retrival_request_iter_grouped_insights():
    elements = {"element1": "prompt1", "element2": "prompt2", "element3": "prompt3"}
    request = InsightsRetrivalRequest.from_raw_params(
        provider="provider",
        model="model",
        entity_id="entity_id",
        elements=elements,
        retrival_group_size=2,
        raw_llm_params={},
    )

    groups = list(request.iter_requested_insights())

    assert len(groups) == 2
    assert isinstance(groups[0], RequestedInsightsGroup)
    assert isinstance(groups[1], RequestedInsightsGroup)


def test_insights_retrival_request_iter_individual_insights():
    elements = {"element1": "prompt1"}
    request = InsightsRetrivalRequest.from_raw_params(
        provider="provider",
        model="model",
        entity_id="entity_id",
        elements=elements,
        retrival_group_size=1,
        raw_llm_params={},
    )

    insights = list(request.iter_requested_insights())

    assert len(insights) == 1
    assert isinstance(insights[0], RequestedInsight)


def test_insights_retrival_request_form_system_prompt():
    elements = {"element1": "prompt1", "element2": "prompt2"}
    request = InsightsRetrivalRequest.from_raw_params(
        provider="provider",
        model="model",
        entity_id="entity_id",
        elements=elements,
        retrival_group_size=2,
        custom_instructions="Custom instructions",
        raw_llm_params={},
    )

    prompt = request.form_system_prompt()
    expected_prompt = (
        SystemPromptBuilder.using_base_prompt(GROUPED_INSIGHTS_RETRIVAL_PROMPT)
        .with_custom_instructions("Custom instructions")
        .form_system_prompt()
    )

    assert prompt == expected_prompt


def test_insights_retrival_config_from_raw_params__no_params__defaults_to_temperature():
    config = InsightsRetrivalConfig.from_raw_params(1, {})

    assert config.temperature == DEFAULT_TEMPERATURE
    assert config.top_p is None
    assert config.model_kwargs is None


def test_insights_retrival_config_from_raw_params__both__discards_top_p():
    config = InsightsRetrivalConfig.from_raw_params(1, {"temperature": 0.5, "top_p": 0.9})

    assert config.temperature == 0.5
    assert config.top_p is None
    assert config.model_kwargs is None


def test_insights_retrival_request_llm_params__includes_model_kwargs():
    request = InsightsRetrivalRequest.from_raw_params(
        provider="provider",
        model="model",
        entity_id="entity_id",
        elements={"element1": "prompt1"},
        retrival_group_size=1,
        raw_llm_params={"temperature": 0.5, "reasoning_effort": "high"},
    )

    llm_params = request.llm_params

    assert llm_params.temperature == 0.5
    assert llm_params.model_kwargs == {"reasoning_effort": "high"}
