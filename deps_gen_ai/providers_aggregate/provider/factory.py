from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from dependency_injector import containers

from deps_gen_ai.common import LLM, ProvidersConfig

TProvider = TypeVar("TProvider", covariant=True)

__all__ = ["BaseProviderFactory"]


class BaseProviderFactory(ABC, Generic[TProvider]):
    llms_config: ProvidersConfig

    @abstractmethod
    def provider_from_dependencies(
        self,
        context_creators: containers.DynamicContainer,
        llms_config: ProvidersConfig,
    ) -> TProvider:
        ...

    def get_models_for_application(self, provider_code: str, application_name: str) -> list[LLM]:
        if (provider_applications := self.llms_config["providers"].get(provider_code)) is not None:
            if (models := provider_applications.get(application_name)) is not None:
                return [
                    LLM(
                        name=model["name"],
                        code=model["code"],
                        context_type=model["context_type"],
                        vendor_code_regex=model["vendor_code_regex"],
                        description=model["description"],
                        legacy=model.get("legacy", False),
                        parameter_support=model.get("parameter_support", []),
                    )
                    for model in models
                ]

        return []
