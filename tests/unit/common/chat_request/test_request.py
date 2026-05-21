from deps_gen_ai.common import ChatRequest, PageSpan
from deps_gen_ai.common.chat_request.sys_prompts import CHAT_SYSTEM_PROMPT
from deps_gen_ai.constants import DEFAULT_TEMPERATURE
from tests.factories import ChatRequestFactory, QueryFactory


def test_chat_request__from_raw__ok():
    query = QueryFactory()
    chat_request = ChatRequest.from_raw(
        provider="test_provider",
        model="test_model",
        entity_id="entity_1",
        query=query,
    )

    assert chat_request.provider == "test_provider"
    assert chat_request.model == "test_model"
    assert chat_request.entity_id == "entity_1"
    assert chat_request.history is None


def test_chat_request__from_raw__with_history__history_set():
    query = QueryFactory()
    raw_history = {"completions": [{"question": "What is this?", "response": "This is a test."}]}
    chat_request = ChatRequest.from_raw(
        provider="test_provider",
        model="test_model",
        entity_id="entity_1",
        query=query,
        history=raw_history,
    )

    assert chat_request.history is not None
    assert len(chat_request.history.elements) == 1
    assert chat_request.history.elements[0].question == "What is this?"
    assert chat_request.history.elements[0].response == "This is a test."


def test_chat_request__from_raw__with_page_span__span_set():
    query = QueryFactory()
    page_span = PageSpan(start=1, end=3)
    chat_request = ChatRequest.from_raw(
        provider="test_provider",
        model="test_model",
        entity_id="entity_1",
        query=query,
        page_span=page_span,
    )

    assert chat_request.span == PageSpan(start=1, end=3)
    assert chat_request.span.start == 1
    assert chat_request.span.end == 3


def test_chat_request__from_raw__with_files__files_set():
    query = QueryFactory()
    files = ["a/b/c.png"]
    chat_request = ChatRequest.from_raw(
        provider="test_provider",
        model="test_model",
        entity_id="entity_1",
        query=query,
        files=files,
    )

    assert chat_request.context.files is not None
    assert len(chat_request.context.files) == 1
    assert chat_request.context.files[0].filepath == "a/b/c.png"


def test_chat_request__llm_params__returns_defaults():
    chat_request = ChatRequestFactory()

    assert chat_request.llm_params.temperature == DEFAULT_TEMPERATURE
    assert chat_request.llm_params.top_p is None
    assert chat_request.chat_system_instruction == CHAT_SYSTEM_PROMPT


def test_chat_request__entity_id__returns_context_entity_id():
    query = QueryFactory()
    chat_request = ChatRequest.from_raw(
        provider="test_provider",
        model="test_model",
        entity_id="my_entity",
        query=query,
    )

    assert chat_request.entity_id == "my_entity"
