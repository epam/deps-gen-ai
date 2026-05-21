import logging
from typing import TypeAlias

from ..exceptions import ModelNotFound
from .llm import LLM

__all__ = ["ModelsMapper"]

StaticModelCode: TypeAlias = str
ProviderModelCode: TypeAlias = str


class ModelsMapper:
    def __init__(self, static_models: list[LLM], provider_models: list[ProviderModelCode]) -> None:
        """
        :param static_models: list of hardcoded models that are supported by the application
            (can safely be referenced outside of Gen AI Package as those codes will not change)
        :param provider_models: a list of models provider's API returns as supported
            (can't be referenced outside of Gen AI Package as provider can change those codes at any time)
        """

        self._static_models = static_models
        self._provider_models = provider_models
        self._logger = logging.getLogger(self.__class__.__name__)

        self.mapping = self._perform_mapping()
        self.static_models = list(
            filter(
                lambda llm: llm.code in self.mapping,
                static_models,
            ),
        )

    def get_provider_model(self, code: StaticModelCode) -> ProviderModelCode:
        if code not in self.mapping:
            raise ModelNotFound(code)

        return self.mapping[code]

    def _perform_mapping(self) -> dict[StaticModelCode, ProviderModelCode]:
        mapping: dict[StaticModelCode, ProviderModelCode] = {}

        for static_model in self._static_models:
            matched_provider_models = self._find_matched_provider_models(static_model)

            if not matched_provider_models:
                self._logger.warning(
                    f"Cloud not build mapping for {static_model.name}, "
                    f"no provider model matched it's regex: {static_model.vendor_code_regex.pattern}.",
                )
                continue

            # Getting minimal length model code, as it's the most likely to the default one
            mapping[static_model.code] = min(matched_provider_models, key=len)

        return mapping

    def _find_matched_provider_models(self, static_model: LLM) -> list[ProviderModelCode]:
        return [
            provider_model_code
            for provider_model_code in self._provider_models
            if static_model.vendor_code_regex.match(provider_model_code)
        ]
