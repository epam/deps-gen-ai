import factory
from faker import Faker

from deps_gen_ai.common import (
    ContextReference,
    InsightsRetrivalConfig,
    InsightsRetrivalRequest,
)

from .query import QueryFactory

__all__ = ["InsightsRetrivalRequestFactory"]

_faker = Faker()


class InsightsRetrivalRequestFactory(factory.Factory):
    class Meta:
        model = InsightsRetrivalRequest

    provider = _faker.pystr()
    model = _faker.pystr()
    context = factory.LazyFunction(lambda: ContextReference(entity_id=_faker.pystr()))
    custom_instructions = _faker.sentence()
    elements = factory.LazyFunction(lambda: {f"element_{i}": QueryFactory() for i in range(3)})
    config = factory.LazyFunction(
        lambda: InsightsRetrivalConfig(
            retrival_group_size=_faker.random.randint(1, 5),
            temperature=_faker.pyfloat(positive=True, min_value=0, max_value=1),
            top_p=_faker.pyfloat(positive=True, min_value=0, max_value=1),
        ),
    )
