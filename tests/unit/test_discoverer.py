import pytest

from deps_gen_ai.exceptions import InvalidProjectStructureError
from deps_gen_ai.providers import ProviderCode
from deps_gen_ai.providers_aggregate import ProvidersDiscoverer


def test_discoverer__random_path__invalid_project() -> None:
    discoverer = ProvidersDiscoverer("random_path")

    with pytest.raises(InvalidProjectStructureError):
        discoverer.discover([ProviderCode.EPAM_DIAL])


def test_discoverer__valid_path__no_providers__error(
    extras_folder_path: str,
) -> None:
    discoverer = ProvidersDiscoverer(extras_folder_path)

    with pytest.raises(InvalidProjectStructureError):
        discoverer.discover([])


def test_discoverer__valid_path__dial_discovered(
    extras_folder_path: str,
) -> None:
    discoverer = ProvidersDiscoverer(extras_folder_path)

    providers = discoverer.discover([ProviderCode.EPAM_DIAL])

    assert len(providers) == 1
    assert ProviderCode.EPAM_DIAL in providers


def test_discoverer__valid_path__all_discovered(
    extras_folder_path: str,
) -> None:
    discoverer = ProvidersDiscoverer(extras_folder_path)

    providers = discoverer.discover([ProviderCode.EPAM_DIAL, ProviderCode.OPENAI, ProviderCode.AZURE])

    assert len(providers) == 3
    assert ProviderCode.EPAM_DIAL in providers
    assert ProviderCode.OPENAI in providers
    assert ProviderCode.AZURE in providers
