from dependency_injector import containers

from deps_gen_ai.common import ProvidersConfig
from deps_gen_ai.providers_aggregate.provider.factory import BaseProviderFactory

from .applications import (
    MultimodalApplication,
    PlainBlobApplication,
    PlainLayoutApplication,
)
from .provider import AWSBedrockProvider
from .settings import Settings

__all__ = ["Factory"]


class Factory(BaseProviderFactory[AWSBedrockProvider]):
    config: Settings

    def provider_from_dependencies(
        self,
        context_creators: containers.DynamicContainer,
        llms_config: ProvidersConfig,
    ) -> AWSBedrockProvider:
        self.config = Settings()
        self.llms_config = llms_config

        return AWSBedrockProvider(
            apps=[
                PlainLayoutApplication(
                    access_key=self.config.access_key,
                    secret_key=self.config.secret_key,
                    region=self.config.region,
                    max_tokens=self.config.max_tokens,
                    layout_cc=context_creators.plain_layout_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=AWSBedrockProvider.info().code,
                        application_name=PlainLayoutApplication.name(),
                    ),
                ),
                PlainBlobApplication(
                    access_key=self.config.access_key,
                    secret_key=self.config.secret_key,
                    region=self.config.region,
                    max_tokens=self.config.max_tokens,
                    blob_cc=context_creators.plain_blob_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=AWSBedrockProvider.info().code,
                        application_name=PlainBlobApplication.name(),
                    ),
                ),
                MultimodalApplication(
                    access_key=self.config.access_key,
                    secret_key=self.config.secret_key,
                    region=self.config.region,
                    blob_cc=context_creators.plain_blob_cc(),
                    layout_cc=context_creators.plain_layout_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=AWSBedrockProvider.info().code,
                        application_name=MultimodalApplication.name(),
                    ),
                ),
            ],
        )
