import factory
from faker import Faker

from deps_gen_ai.common.history import ChatHistory, ChatUnit

__all__ = ["ChatUnitFactory", "ChatHistoryFactory"]

_faker = Faker()


class ChatUnitFactory(factory.Factory):
    class Meta:
        model = ChatUnit

    question = _faker.sentence()
    response = _faker.sentence()


class ChatHistoryFactory(factory.Factory):
    class Meta:
        model = ChatHistory

    elements = factory.LazyFunction(lambda: [ChatUnitFactory() for _ in range(3)])
