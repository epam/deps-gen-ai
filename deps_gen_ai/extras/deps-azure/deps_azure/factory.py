from dependency_injector import containers

from deps_gen_ai.common import ProvidersConfig
from deps_gen_ai.providers_aggregate.provider.factory import BaseProviderFactory

from .applications import PlainLayoutApplication
from .provider import AzureOpenAIProvider
from .settings import Settings

__all__ = ["Factory"]


class Factory(BaseProviderFactory[AzureOpenAIProvider]):
    config: Settings

    def provider_from_dependencies(
        self,
        context_creators: containers.DynamicContainer,
        llms_config: ProvidersConfig,
    ) -> AzureOpenAIProvider:
        self.config = Settings()
        self.llms_config = llms_config

        return AzureOpenAIProvider(
            apps=[
                PlainLayoutApplication(
                    azure_api_key=self.config.api_key,
                    azure_endpoint=self.config.endpoint,
                    azure_api_version=self.config.api_version,
                    layout_cc=context_creators.plain_layout_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=AzureOpenAIProvider.info().code,
                        application_name=PlainLayoutApplication.name(),
                    ),
                ),
            ],
        )
