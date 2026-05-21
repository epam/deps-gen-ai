from dependency_injector import containers
from deps_dial.applications import PlainBlobApplication, PlainLayoutApplication
from deps_dial.client import EPAMDialClient
from deps_dial.provider import EPAMDialProvider
from deps_dial.settings import EPAMDialSettings

from deps_gen_ai.common import ProvidersConfig
from deps_gen_ai.providers_aggregate.provider.factory import BaseProviderFactory

__all__ = ["Factory"]


class Factory(BaseProviderFactory[EPAMDialProvider]):
    config: EPAMDialSettings

    def provider_from_dependencies(
        self,
        context_creators: containers.DynamicContainer,
        llms_config: ProvidersConfig,
    ) -> EPAMDialProvider:
        self.config = EPAMDialSettings()
        self.llms_config = llms_config

        dial_client = self._make_client()

        return EPAMDialProvider(
            apps=[
                PlainLayoutApplication(
                    dial_client=dial_client,
                    layout_cc=context_creators.plain_layout_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=EPAMDialProvider.info().code,
                        application_name=PlainLayoutApplication.name(),
                    ),
                ),
                PlainBlobApplication(
                    dial_client=dial_client,
                    blob_cc=context_creators.plain_blob_cc(),
                    static_models=self.get_models_for_application(
                        provider_code=EPAMDialProvider.info().code,
                        application_name=PlainBlobApplication.name(),
                    ),
                ),
            ],
        )

    def _make_client(self) -> EPAMDialClient:
        return EPAMDialClient(
            endpoint=self.config.endpoint,
            api_key=self.config.api_key,
            api_version=self.config.api_version,
        )
