from typing import Any, Callable, Literal, Type, cast

from pydantic import BaseModel, create_model

from ...llm_response import OpenAPIV3Schema
from ..query import Query
from ..types import ElementCode

__all__ = ["GroupedStructureFactory"]


class GroupedStructureFactory:
    """
    Create Open API V3 schema for LLM's structured response output for a GroupedQuery.
    Schema forces model to return a dict with keys for each element in the GroupedQuery.

    For a query with exactly one prompt and a response_model, this will use that model's schema,
    otherwise use a plain string schema.
    """

    def __init__(self, queries: dict[ElementCode, Query]) -> None:
        self.queries = queries

        self._schema_to_factory: dict[Literal["BaseModel", "dict", "None"], Callable[[], OpenAPIV3Schema]] = {
            "BaseModel": self._schema_to_factory_basemodel,
            "dict": self._schema_to_factory_dict,
            "None": self._schema_to_factory_dict,
        }

    @classmethod
    def from_queries(cls, queries: dict[ElementCode, Query]) -> "GroupedStructureFactory":
        return cls(queries=queries)

    def compile_response_model(self) -> OpenAPIV3Schema:
        schema_type = self._validate_consistent_schema_type()

        return self._schema_to_factory[schema_type]()

    def _validate_consistent_schema_type(self) -> Literal["BaseModel", "dict", "None"]:
        """
        We need to make sure that either all response models are BaseModel either all response models are dict
        This is needed, because it's impossible to mix them into one Structured schema definition
        """
        types: set[Literal["BaseModel", "dict"]] = {
            "BaseModel" if isinstance(q.response_model, type) and issubclass(q.response_model, BaseModel) else "dict"
            for q in self.queries.values()
            if q.chain_length == 1 and q.response_model is not None
        }

        if len(types) > 1:
            raise ValueError(
                f"Inconsistent response model types found in queries: {types}. "
                "All response models must be either all Pydantic BaseModel subclasses or all dicts."
            )

        return types.pop() if types else "None"

    def _schema_to_factory_basemodel(self) -> OpenAPIV3Schema:
        fields: dict[str, Type[BaseModel] | Type[str]] = {}

        for element_code, query in self.queries.items():
            if query.chain_length == 1 and query.response_model is not None:
                fields[element_code] = query.response_model
            else:
                fields[element_code] = str

        dynamic_grouped_response_model = create_model(
            "DynamicGroupedResponseModel",
            **fields,
        )

        return dynamic_grouped_response_model.model_json_schema()

    def _schema_to_factory_dict(self) -> OpenAPIV3Schema:
        properties: dict[str, dict[str, Any]] = {}
        required: list[str] = []

        for element_code, query in self.queries.items():
            if query.chain_length == 1 and query.response_model is not None:
                properties[element_code] = cast(dict[str, Any], query.response_model)
            else:
                properties[element_code] = {
                    "type": "string",
                    "description": f"Raw text output for element `{element_code}`",
                }

            required.append(element_code)

        return {
            "type": "object",
            "properties": properties,
            "required": required,
            "title": "DynamicGroupedResponseModel",
        }
