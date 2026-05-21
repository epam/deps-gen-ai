import json
import logging
import re
from dataclasses import dataclass
from typing import Any, Callable, Generic

from langchain_core.messages import AIMessage
from pydantic.main import BaseModel

from .types import RawStructuredResponse, TResponseModel
from .utils import langchain_confidence_from_response

__all__ = ["LLMResponse"]

_REFERENCE_PATTERN = re.compile(r"\[\d+]")
_EXTRA_SPACES_PATTERN = re.compile(r"\s{2,}")

_logger = logging.getLogger(__name__)


@dataclass
class LLMResponse(Generic[TResponseModel]):
    content: str
    success: bool = True
    confidence: float | None = None
    parsed: TResponseModel | None = None

    @classmethod
    def from_langchain_message(
        cls,
        langchain_response: AIMessage,
    ) -> "LLMResponse":
        return cls(
            content=str(langchain_response.content),
            parsed=None,
            confidence=langchain_confidence_from_response(langchain_response),
        )

    @classmethod
    def from_pydantic_response(
        cls,
        response_model: BaseModel,
    ) -> "LLMResponse":
        return cls(
            content=response_model.model_dump_json(),
            parsed=response_model,
        )

    @classmethod
    def from_structured_output(
        cls,
        structured_response: RawStructuredResponse,
    ) -> "LLMResponse":
        raw_response = structured_response["raw"]

        if structured_response["parsing_error"] is not None:
            return cls(content=str(raw_response.content), success=False)

        return cls(
            content=str(raw_response.content),
            parsed=structured_response["parsed"],  # type: ignore
            confidence=langchain_confidence_from_response(raw_response),
        )

    def clear_references(self) -> None:
        self.content = _EXTRA_SPACES_PATTERN.sub(" ", _REFERENCE_PATTERN.sub("", self.content)).strip()

    def interpret_response_as_grouped(self, requested_elements: list[str]) -> dict[str, "LLMResponse"]:
        """
        **Used for legacy models that do not support structured output.**

        Trying to interpret the response as a JSON-like data holding multiple insights for different elements.
        Each insight is checked to be a JSON object with Reasoning and the Final Result.
        Raises JSONDecodeError if the response is not a valid JSON.
        """
        self.content = self._clean_output_to_valid_json()

        deserialized = json.loads(self.content)

        if isinstance(deserialized, list):
            return self._try_correspond_array_with_elements(deserialized, requested_elements)

        return {
            element_code: self._insight_from_structured_response(insight)
            for element_code, insight in deserialized.items()
        }

    def _clean_output_to_valid_json(self) -> str:
        """
        This step is redundant for most of the models, as we use `response_format` to control the output.
        But some models may not support this parameter, so we need to strip the response.
        """
        preprocessors: list[Callable[[str], str]] = [
            lambda txt: txt.strip("`"),
            lambda txt: txt.strip(),
            lambda txt: txt.replace("json", "", 1).strip() if txt.startswith("json") else txt,
        ]

        for preprocessor in preprocessors:
            self.content = preprocessor(self.content)

        return self.content

    def _try_correspond_array_with_elements(
        self,
        insights_array: list[str | list | dict],
        requested_elements: list[str],
    ) -> dict[str, "LLMResponse"]:
        _logger.info("Model returned Array `[]` instead of an object `{}`. Trying to map the elements...")

        if len(insights_array) != len(requested_elements):
            _logger.warning(
                "The number of elements in the response array: `%s` != number of requested elements: `%s`.",
                str(insights_array),
                str(requested_elements),
            )

        return {
            element_code: self._insight_from_structured_response(insight)
            for element_code, insight in zip(requested_elements, insights_array)
        }

    def _insight_from_structured_response(self, insight: str | dict[str, Any] | list[Any]) -> "LLMResponse":
        if isinstance(insight, str):
            return LLMResponse(content=insight, confidence=self.confidence, success=self.success)

        return LLMResponse(
            content=json.dumps(insight, ensure_ascii=False, indent=2),
            parsed=insight,
            confidence=self.confidence,
            success=self.success,
        )
