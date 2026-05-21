import factory
from faker import Faker
from pydantic import BaseModel

from deps_gen_ai.common import Prompt, PromptChain, Query

__all__ = ["QueryFactory"]

_faker = Faker()


class _MockResponseModel(BaseModel):
    result: str = "test"


class QueryFactory(factory.Factory):
    class Meta:
        model = Query

    chain = factory.LazyFunction(
        lambda: PromptChain(
            prompts=[Prompt(content=_faker.text(max_nb_chars=100)) for _ in range(_faker.random_int(min=1, max=5))]
        )
    )
    response_model = factory.LazyFunction(lambda: _MockResponseModel if _faker.boolean() else None)
