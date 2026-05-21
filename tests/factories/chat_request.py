import factory
from faker import Faker

from deps_gen_ai.common import ChatRequest, ContextReference

from .query import QueryFactory

__all__ = ["ChatRequestFactory"]

_faker = Faker()


class ChatRequestFactory(factory.Factory):
    class Meta:
        model = ChatRequest

    provider = _faker.pystr()
    model = _faker.pystr()
    context = factory.LazyFunction(lambda: ContextReference(entity_id=_faker.pystr()))
    query = factory.SubFactory(QueryFactory)
