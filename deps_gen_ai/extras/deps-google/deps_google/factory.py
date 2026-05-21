from dependency_injector import containers

from deps_gen_ai.common import ProvidersConfig
from deps_gen_ai.providers_aggregate.provider.factory import BaseProviderFactory

from .applications import (
    FileBasedAgenticApplication,
    MultimodalAgenticApplication,
    PlainLayoutApplication,
)
from .provider import GoogleProvider
from .settings import Settings

__all__ = ["Factory"]


class Factory(BaseProviderFactory[GoogleProvider]):
    config: Settings

    def provider_from_dependencies(
        self,
        context_creators: containers.DynamicContainer,
        llms_config: ProvidersConfig,
    ) -> GoogleProvider:
        self.config = Settings()
        self.llms_config = llms_config

        return GoogleProvider(
            apps=[
                PlainLayoutApplication(
                    api_key=self.config.api_key,
                    layout_cc=context_creators.plain_layout_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=GoogleProvider.info().code,
                        application_name=PlainLayoutApplication.name(),
                    ),
                ),
                FileBasedAgenticApplication(
                    api_key=self.config.api_key,
                    environment=self.config.environment,
                    blob_cc=context_creators.plain_blob_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=GoogleProvider.info().code,
                        application_name=FileBasedAgenticApplication.name(),
                    ),
                ),
                MultimodalAgenticApplication(
                    api_key=self.config.api_key,
                    environment=self.config.environment,
                    blob_cc=context_creators.plain_blob_cc(),
                    layout_cc=context_creators.plain_layout_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=GoogleProvider.info().code,
                        application_name=MultimodalAgenticApplication.name(),
                    ),
                ),
            ],
        )
