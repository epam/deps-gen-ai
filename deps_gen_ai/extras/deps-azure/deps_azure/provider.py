from deps_gen_ai.common import Provider
from deps_gen_ai.providers import ProviderCode
from deps_gen_ai.providers_aggregate import BaseLLMProvider

__all__ = ["AzureOpenAIProvider"]


class AzureOpenAIProvider(BaseLLMProvider):
    @classmethod
    def info(cls) -> Provider:
        return Provider(
            code=ProviderCode.AZURE,
            name="Microsoft Azure",
        )
