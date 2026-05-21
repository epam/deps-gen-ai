import os
from typing import Any, Type

from dependency_injector import containers, providers, resources

from deps_gen_ai.common import Blob
from deps_gen_ai.context_creators.blob_context import (
    IBlobLoader,
    IFileLoader,
    PlainBlobContextCreator,
)
from deps_gen_ai.context_creators.interface import ICreateContext
from deps_gen_ai.context_creators.layout_context import (
    ILayoutLoader,
    PlainLayoutContextCreator,
)
from deps_gen_ai.loaders import (
    BlobLoader,
    DocumentLoader,
    FileLoader,
    LayoutLoader,
    SourceFileLoader,
)
from deps_gen_ai.providers import ProviderCode
from deps_gen_ai.providers_aggregate import (
    BaseLLMProvider,
    BaseProviderFactory,
    ProvidersAggregate,
    ProvidersDiscoverer,
)


class ContentLoaders(containers.DeclarativeContainer):
    config: providers.Configuration = providers.Configuration()
    user = providers.Dependency(instance_of=object)

    document_loader: providers.Singleton[IBlobLoader] = providers.Singleton(
        DocumentLoader,
        base_url=config.document_service.url,
        timeout=config.document_service.timeout,
        user=user,
    )

    source_file_loader: providers.Singleton[IBlobLoader] = providers.Singleton(
        SourceFileLoader,
        base_url=config.file_service.url,
        timeout=config.file_service.timeout,
        user=user,
    )

    blob_loader: providers.Singleton[IBlobLoader] = providers.Singleton(
        BlobLoader,
        document=document_loader,
        file=source_file_loader,
    )

    layout_loader: providers.Singleton[ILayoutLoader] = providers.Singleton(
        LayoutLoader,
        base_url=config.parsing_service.url,
        timeout=config.parsing_service.timeout,
        user=user,
    )

    file_loader: providers.Singleton[IFileLoader] = providers.Singleton(
        FileLoader,
        base_url=config.file_storage.url,
        timeout=config.file_storage.timeout,
        user=user,
    )


class ContextCreators(containers.DeclarativeContainer):
    config: providers.Configuration = providers.Configuration()
    content_loaders = providers.DependenciesContainer()

    plain_layout_cc: providers.Singleton[ICreateContext[str]] = providers.Singleton(
        PlainLayoutContextCreator,
        loader=content_loaders.layout_loader,
    )

    plain_blob_cc: providers.Singleton[ICreateContext[Blob]] = providers.Singleton(
        PlainBlobContextCreator,
        loader=content_loaders.blob_loader,
        file_loader=content_loaders.file_loader,
    )


class ProvidersAggregateResource(resources.Resource):
    extras_folder_path: str = f"{os.path.dirname(__file__)}/extras"

    def init(
        self,
        supported_providers: list[ProviderCode],
        context_creators: containers.DynamicContainer,
        config: dict[str, Any],
    ) -> ProvidersAggregate:
        factories: dict[ProviderCode, Type[BaseProviderFactory]] = ProvidersDiscoverer(
            self.extras_folder_path
        ).discover(supported_providers)

        providers_: dict[ProviderCode, BaseLLMProvider] = {  # noqa: WPS120
            ProviderCode(code): factory().provider_from_dependencies(
                context_creators=context_creators,
                llms_config=config["llms_config"],
            )
            for code, factory in factories.items()
        }

        return ProvidersAggregate(providers=providers_)


class Containers(containers.DeclarativeContainer):
    config: providers.Configuration = providers.Configuration()
    user = providers.Dependency(instance_of=object)

    content_loaders: providers.Container[ContentLoaders] = providers.Container(
        ContentLoaders,
        config=config,
        user=user,
    )

    context_creators: providers.Container[ContextCreators] = providers.Container(
        ContextCreators,
        config=config,
        content_loaders=content_loaders,
    )

    aggregate: providers.Provider[ProvidersAggregate] = providers.Resource(
        ProvidersAggregateResource,
        supported_providers=config.supported_providers,
        context_creators=context_creators,
        config=config,
    )
