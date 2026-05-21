from dependency_injector import containers

from deps_gen_ai.common import ProvidersConfig
from deps_gen_ai.providers_aggregate.provider.factory import BaseProviderFactory

from .applications import PlainLayoutApplication
from .provider import OpenAIProvider
from .settings import Settings

__all__ = ["Factory"]


class Factory(BaseProviderFactory[OpenAIProvider]):
    config: Settings

    def provider_from_dependencies(
        self,
        context_creators: containers.DynamicContainer,
        llms_config: ProvidersConfig,
    ) -> OpenAIProvider:
        self.config = Settings()
        self.llms_config = llms_config

        return OpenAIProvider(
            apps=[
                PlainLayoutApplication(
                    openai_key=self.config.api_key,
                    layout_cc=context_creators.plain_layout_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=OpenAIProvider.info().code,
                        application_name=PlainLayoutApplication.name(),
                    ),
                ),
            ],
        )
