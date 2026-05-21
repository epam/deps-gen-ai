from deps_gen_ai.context_creators.layout_context.model.key_value import KeyValue


def test_key_value__textification() -> None:
    key_value = KeyValue(key="Key", value="Value")

    assert key_value.textify() == "`Key`: `Value`"
