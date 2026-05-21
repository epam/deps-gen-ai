from deps_gen_ai.common import Provider
from deps_gen_ai.providers import ProviderCode
from deps_gen_ai.providers_aggregate import BaseLLMProvider

__all__ = ["EPAMDialProvider"]


class EPAMDialProvider(BaseLLMProvider):
    @classmethod
    def info(cls) -> Provider:
        return Provider(
            code=ProviderCode.EPAM_DIAL,
            name="EPAM DIAL",
        )
