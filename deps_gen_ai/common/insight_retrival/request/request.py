import logging
from dataclasses import dataclass
from typing import Any, Generator

from deps_gen_ai.common.context_reference import ContextReference
from deps_gen_ai.common.llm_params import LLMParams
from deps_gen_ai.common.system_prompts import SystemPromptBuilder
from deps_gen_ai.constants import DEFAULT_TEMPERATURE

from ...page_span import PageSpan
from ..query import Query
from ..types import ElementCode
from .requested_insight import RequestedInsight, RequestedInsightsGroup
from .sys_prompts import GROUPED_INSIGHTS_RETRIVAL_PROMPT, INSIGHTS_RETRIVAL_PROMPT

__all__ = ["InsightsRetrivalRequest", "InsightsRetrivalConfig"]

_logger = logging.getLogger(__name__)


@dataclass
class InsightsRetrivalConfig:
    retrival_group_size: int
    temperature: float | None = None
    top_p: float | None = None
    model_kwargs: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.retrival_group_size < 1:
            raise ValueError("retrival_group_size must be greater than 0!")
        if self.temperature is not None and (self.temperature < 0 or self.temperature > 2):
            raise ValueError("Temperature value must be between 0 and 2!")
        if self.top_p is not None and (self.top_p < 0 or self.top_p > 1):
            raise ValueError("TopP value must be between 0 and 1!")

    @classmethod
    def from_raw_params(cls, retrival_group_size: int, raw_llm_params: dict[str, Any]) -> "InsightsRetrivalConfig":
        temperature = raw_llm_params.pop("temperature", None)
        top_p = raw_llm_params.pop("top_p", None)
        if temperature is None and top_p is None:
            temperature = DEFAULT_TEMPERATURE
        elif temperature is not None and top_p is not None:
            top_p = None
        return cls(
            retrival_group_size=retrival_group_size,
            temperature=temperature,
            top_p=top_p,
            model_kwargs=raw_llm_params if raw_llm_params else None,
        )


@dataclass
class InsightsRetrivalRequest:
    provider: str
    model: str
    context: ContextReference
    elements: dict[ElementCode, Query]
    config: InsightsRetrivalConfig
    custom_instructions: str | None = None

    @classmethod
    def from_raw_params(
        cls,
        provider: str,
        model: str,
        elements: dict[ElementCode, Query],
        raw_llm_params: dict[str, Any],
        custom_instructions: str | None = None,
        retrival_group_size: int | None = None,
        entity_id: str | None = None,
        filepath: str | None = None,
        file_blob: bytes | None = None,
        page_span: PageSpan | None = None,
        files: list[str] | None = None,
    ) -> "InsightsRetrivalRequest":
        return cls(
            provider=provider,
            model=model,
            context=ContextReference.from_raw_params(
                entity_id=entity_id,
                filepath=filepath,
                blob=file_blob,
                pages=page_span,
                files=files,
            ),
            elements=elements,
            custom_instructions=custom_instructions,
            config=InsightsRetrivalConfig.from_raw_params(retrival_group_size, raw_llm_params),
        )

    def iter_requested_insights(self) -> Generator[RequestedInsightsGroup | RequestedInsight, None, None]:
        if self.use_grouping():
            return self._iter_grouped_insights()

        return self._iter_individual_insights()

    def form_system_prompt(self) -> str:
        builder = SystemPromptBuilder.using_base_prompt(
            prompt=GROUPED_INSIGHTS_RETRIVAL_PROMPT if self.use_grouping() else INSIGHTS_RETRIVAL_PROMPT,
        )

        if self.custom_instructions is not None:
            builder.with_custom_instructions(self.custom_instructions)

        return builder.form_system_prompt()

    @property
    def retrival_group_size(self) -> int:
        return self.config.retrival_group_size

    def use_grouping(self) -> bool:
        return self.retrival_group_size > 1 and len(self.elements) > 1

    @property
    def llm_params(self) -> LLMParams:
        return LLMParams(
            temperature=self.config.temperature,
            top_p=self.config.top_p,
            model_kwargs=self.config.model_kwargs,
        )

    def _iter_grouped_insights(self) -> Generator[RequestedInsightsGroup, None, None]:
        loaded_elements: list[tuple[ElementCode, Query]] = list(self.elements.items())

        for group_idx in range(0, len(loaded_elements), self.retrival_group_size):
            grouped_elements: dict[ElementCode, Query] = dict(
                loaded_elements[group_idx : group_idx + self.retrival_group_size],
            )

            yield RequestedInsightsGroup(elements=grouped_elements)

    def _iter_individual_insights(self) -> Generator[RequestedInsight, None, None]:
        for code, query in self.elements.items():
            yield RequestedInsight(code=code, query=query)
