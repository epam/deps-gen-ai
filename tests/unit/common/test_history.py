from langchain_core.chat_history import InMemoryChatMessageHistory

from deps_gen_ai.common import ChatHistory


def test_chat_history__langchain_history(chat_history: ChatHistory) -> None:
    target_history = InMemoryChatMessageHistory()
    for element in chat_history.elements:
        target_history.add_user_message(element.question)
        target_history.add_ai_message(element.response)

    assert chat_history.as_langchain_chat_history() == target_history


def test_chat_history__raw_google_history(chat_history: ChatHistory) -> None:
    raw_messages = chat_history.as_raw_google_chat_history()

    expected_contents: list[str] = []
    for element in chat_history.elements:
        expected_contents.append(element.question)
        expected_contents.append(element.response)

    assert len(raw_messages) == len(chat_history.elements) * 2

    for raw_message, target_message in zip(raw_messages, expected_contents):
        assert raw_message["role"] in ["user", "model"]
        assert raw_message["parts"][0]["text"] == target_message
