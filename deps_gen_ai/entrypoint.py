import logging
from contextvars import ContextVar

from deps_gen_ai.containers import Containers
from deps_gen_ai.providers_aggregate import ProvidersAggregate
from deps_gen_ai.settings import Settings

__all__ = ["init_providers_aggregate"]

LOGGER_NAMES = (
    "google_genai",
    "google_genai.models",
    "httpx",
    "httpcore",
    "langchain_aws",
)

for name in LOGGER_NAMES:
    logging.getLogger(name).setLevel(logging.WARNING)


def init_containers(user: ContextVar) -> Containers:
    settings = Settings()
    containers = Containers(user=user)

    containers.config.from_dict(settings.model_dump())

    containers.init_resources()

    return containers


def init_providers_aggregate(user_context: ContextVar) -> ProvidersAggregate:
    containers = init_containers(user=user_context)

    return containers.aggregate()
