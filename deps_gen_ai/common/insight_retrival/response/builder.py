import json
import logging
from typing import Self, cast

from deps_gen_ai.common.error_handler import form_message_from_exception
from deps_gen_ai.common.llm_response import (
    AnyLLMResponse,
    GroupedLLMResponse,
    LLMResponse,
)

from ..request import RequestedInsight, RequestedInsightsGroup
from ..types import ElementCode
from .response import RetrievedInsights

__all__ = ["RetrievedInsightsBuilder"]


class RetrievedInsightsBuilder:
    def __init__(self, codes: set[ElementCode]) -> None:
        self._element_codes = codes
        self._composite_insights: dict[ElementCode, LLMResponse] = {}

        self._logger = logging.getLogger(self.__class__.__name__)

    @classmethod
    def for_elements(cls, codes: set[ElementCode]) -> "RetrievedInsightsBuilder":
        return cls(codes)

    def record_insight(
        self,
        insight: RequestedInsight | RequestedInsightsGroup,
        response: AnyLLMResponse,
    ) -> Self:
        if isinstance(insight, RequestedInsightsGroup):
            return self._record_insight_group(insight, response)

        return self._record_individual_insight(insight.code, cast(LLMResponse, response))

    def record_fatal_error(self, ex: Exception) -> Self:
        self._logger.error(
            "Fatal error occurred during extraction %s: `%s`",
            ex.__class__.__name__,
            str(ex),
            exc_info=True,
        )

        for code in self._element_codes:
            self._record_individual_insight(code, form_message_from_exception(ex))

        return self

    def build(self) -> RetrievedInsights:
        if set(self._composite_insights.keys()).symmetric_difference(self._element_codes):
            self._logger.warning(
                "Elements requested and elements retrieved are not the same. Requested: %s, Recorded: %s",
                str(self._element_codes),
                str(list(self._composite_insights.keys())),
            )

        return RetrievedInsights(insights=self._composite_insights)

    def _record_individual_insight(self, code: str, response: LLMResponse) -> Self:
        if code not in self._element_codes:
            self._logger.warning(
                f"Adding non requested element with `{code=}`... Requested elements: {self._element_codes}",
            )

        self._composite_insights[code] = response
        return self

    def _record_insight_group(self, group: RequestedInsightsGroup, response: AnyLLMResponse) -> Self:
        if isinstance(response, LLMResponse) and not response.success:
            return self._record_group_failure(group, response)

        return self._record_group_success(group, response)

    def _record_group_failure(self, group: RequestedInsightsGroup, response: LLMResponse) -> Self:
        for code in group.elements.keys():
            self._record_individual_insight(code, response)

        return self

    def _record_group_success(self, group: RequestedInsightsGroup, response: AnyLLMResponse) -> Self:
        if isinstance(response, LLMResponse):
            return self._record_grouped_from_raw_response(group, response)

        return self._record_grouped_from_parsed_response(response)

    def _record_grouped_from_raw_response(self, group: RequestedInsightsGroup, response: LLMResponse) -> Self:
        try:
            insights: dict[str, LLMResponse] = response.interpret_response_as_grouped(
                requested_elements=list(group.elements.keys()),
            )
        except json.JSONDecodeError as ex:
            self._logger.error(
                "Failed to extract group of elements: `%s`...",
                str(list(group.elements.keys())),
            )
            self._logger.error(
                "Error occurred during json deserialization for LLM Response: ```%s```",
                response.content,
            )

            return self._record_group_failure(group, form_message_from_exception(ex))

        for code, value in insights.items():
            self._record_individual_insight(code=code, response=value)

        return self

    def _record_grouped_from_parsed_response(self, response: GroupedLLMResponse) -> Self:
        for code, element_response in response.elements.items():
            self._record_individual_insight(code=code, response=element_response)

        return self
