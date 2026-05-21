import importlib
import logging
import pkgutil
from pathlib import Path
from types import ModuleType
from typing import Generator, Type

from deps_gen_ai.exceptions import InvalidProjectStructureError
from deps_gen_ai.providers import ProviderCode

from .factory import BaseProviderFactory

__all__ = ["ProvidersDiscoverer"]

FIRST_ELEMENT: int = 0


def _find_suffix(string: str, suffixes: list[str]) -> str | None:
    return next(
        filter(
            lambda suffix: string.endswith(suffix),
            suffixes,
        ),
        None,
    )


class ProvidersDiscoverer:
    def __init__(self, extras_path: str) -> None:
        self.extras_path = Path(extras_path)

        self._logger = logging.getLogger(self.__class__.__name__)

    def discover(self, supported_providers: list[ProviderCode]) -> dict[ProviderCode, Type[BaseProviderFactory]]:
        self._logger.info(f"Looking for providers in {self.extras_path}")

        extras: Generator[Path, None, None] = self.extras_path.glob("*")
        provider_factories: dict[ProviderCode, Type[BaseProviderFactory]] = {}

        for extra_package_path in extras:
            if not extra_package_path.is_dir():
                raise InvalidProjectStructureError("Extras folder mustn't contain any files...")

            if (extra_provider := _find_suffix(extra_package_path.name, list(ProviderCode))) is None:
                raise InvalidProjectStructureError(
                    "Extra folder contains unknown provider. All providers must be mentioned in ProviderCode Enum",
                )

            if extra_provider in supported_providers:
                provider_factories[ProviderCode(extra_provider)] = self._load_provider_factory(extra_package_path)

        if not provider_factories:
            raise InvalidProjectStructureError(
                "Seems like there's no supported providers specified! Please check your configuration."
            )

        self._logger.info(f"In total {len(provider_factories)} providers were discovered.")

        return provider_factories

    def _load_provider_factory(self, extra_package_path: Path) -> Type[BaseProviderFactory]:
        inner_packages: list[pkgutil.ModuleInfo] = list(
            filter(
                lambda module: module.ispkg,
                pkgutil.iter_modules([str(extra_package_path)]),
            ),
        )

        if len(inner_packages) != 1:
            raise InvalidProjectStructureError(
                f"Found invalid project structure in {extra_package_path}. "
                f"Each extra package must contain exactly one package.",
            )

        extra_package: pkgutil.ModuleInfo = inner_packages[FIRST_ELEMENT]
        imported_package: ModuleType = importlib.import_module(extra_package.name)

        self._logger.info(f"Found extra package {extra_package}!")

        try:
            return imported_package.Factory
        except AttributeError:
            raise InvalidProjectStructureError("Each extra package must contain Factory class.")
